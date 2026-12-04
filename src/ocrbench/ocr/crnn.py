"""Small specialised text recogniser (CRNN + CTC) for one interface's fonts.

Proof of concept (RESEARCH_LOG E022): trained only on synthetic renders of the fixture fonts with
random strings and simulated camera degradation, then evaluated on physical camera frames through
the unchanged pipeline. torch is imported lazily so the harness works without it.
"""
from __future__ import annotations

import os
from pathlib import Path

import cv2
import numpy as np

from .base import OCREngine

CHARSET = "0123456789,._ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
IN_H = 32
MAX_W = 320
DEFAULT_MODEL = Path(__file__).resolve().parents[3] / "models" / "crnn_poc.pt"


def to_input(img_bgr_or_gray: np.ndarray) -> np.ndarray:
    """Enhanced crop (dark text on light, any height) -> float32 (IN_H, w) in 0..1, w <= MAX_W."""
    g = img_bgr_or_gray if img_bgr_or_gray.ndim == 2 else cv2.cvtColor(img_bgr_or_gray, cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    nw = int(min(MAX_W, max(8, round(w * IN_H / h))))
    g = cv2.resize(g, (nw, IN_H), interpolation=cv2.INTER_AREA)
    return g.astype(np.float32) / 255.0


def build_model(n_classes: int | None = None):
    import torch.nn as nn

    n_classes = n_classes or len(CHARSET) + 1

    def blk(i, o, pool):
        layers = [nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(inplace=True)]
        if pool:
            layers.append(nn.MaxPool2d(pool))
        return layers

    class CRNN(nn.Module):
        def __init__(self):
            super().__init__()
            self.cnn = nn.Sequential(*blk(1, 32, (2, 2)), *blk(32, 64, (2, 2)), *blk(64, 128, None),
                                     *blk(128, 128, (2, 1)), *blk(128, 192, None), *blk(192, 192, (2, 1)),
                                     *blk(192, 256, (2, 1)))   # 32 -> 1 in height, width / 4
            self.rnn = nn.LSTM(256, 128, num_layers=2, bidirectional=True, batch_first=True, dropout=0.1)
            self.fc = nn.Linear(256, n_classes)

        def forward(self, x):                 # x: (B, 1, 32, W)
            f = self.cnn(x).squeeze(2).permute(0, 2, 1)   # (B, W/4, C)
            y, _ = self.rnn(f)
            return self.fc(y)                 # (B, T, classes); class 0 = CTC blank

    return CRNN()


def greedy_decode(logits) -> list[tuple[str, float]]:
    """logits (B, T, C) torch tensor -> [(text, confidence)]; confidence = min over kept steps of max prob."""
    probs = logits.softmax(-1)
    pmax, idx = probs.max(-1)
    out = []
    for p, ix in zip(pmax.tolist(), idx.tolist()):
        text, conf, prev = [], [], 0
        for pi, c in zip(p, ix):
            if c != 0 and c != prev:
                text.append(CHARSET[c - 1])
                conf.append(pi)
            prev = c
        out.append(("".join(text), float(min(conf)) if conf else 0.0))
    return out


class CRNNEngine(OCREngine):
    """Custom recogniser; model path from OCRBENCH_CRNN_MODEL or models/crnn_poc.pt."""
    name = "crnn-poc"

    def __init__(self):
        self.path = Path(os.environ.get("OCRBENCH_CRNN_MODEL", DEFAULT_MODEL))
        self.model = None

    def available(self) -> tuple[bool, str]:
        try:
            import torch  # noqa: F401
        except ImportError:
            return False, "torch not installed"
        if not self.path.exists():
            return False, f"no trained model at {self.path} (run scripts/train_crnn_poc.py)"
        return True, ""

    def load(self) -> None:
        import torch

        ck = torch.load(self.path, map_location="cpu")
        self.model = build_model()
        self.model.load_state_dict(ck["state_dict"])
        self.model.eval()
        self.meta = ck.get("meta", {})

    def version(self) -> str:
        return f"crnn-poc {self.meta.get('trained', '?')}" if self.model is not None else "crnn-poc"

    def recognize(self, crop_bgr: np.ndarray, kind: str) -> tuple[str, float]:
        import torch

        if self.model is None:
            self.load()
        x = torch.from_numpy(to_input(crop_bgr))[None, None]
        with torch.inference_mode():
            return greedy_decode(self.model(x))[0]
