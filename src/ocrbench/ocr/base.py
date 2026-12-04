"""OCR engine interface, shared preprocessing and shared normalisation.

Every engine is run behind the same preprocessing and the same post-normalisation so that
comparisons isolate the recognition model. Engines return (text, confidence in 0..1).
"""
from __future__ import annotations

import re
from abc import ABC, abstractmethod

import cv2
import numpy as np


class OCREngine(ABC):
    name = "base"

    def available(self) -> tuple[bool, str]:
        return True, ""

    def load(self) -> None:  # model/session creation, excluded from per-crop latency
        pass

    @abstractmethod
    def recognize(self, crop_bgr: np.ndarray, kind: str) -> tuple[str, float]:
        ...

    def version(self) -> str:
        return "unknown"


# ---------- preprocessing (each independently selectable) ----------

def _polarity_fix(gray: np.ndarray) -> np.ndarray:
    return 255 - gray if np.median(gray) < 128 else gray


def _resize_pad(gray: np.ndarray, target_h: int = 64, pad: int = 12) -> np.ndarray:
    h, w = gray.shape[:2]
    s = target_h / h
    interp = cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA
    g = cv2.resize(gray, (max(1, round(w * s)), target_h), interpolation=interp)
    bg = int(np.median(g))
    return cv2.copyMakeBorder(g, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=bg)


def prep_none(crop_bgr: np.ndarray) -> np.ndarray:
    return crop_bgr


def prep_basic(crop_bgr: np.ndarray) -> np.ndarray:
    g = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2GRAY)
    return cv2.cvtColor(_resize_pad(_polarity_fix(g)), cv2.COLOR_GRAY2BGR)


def prep_otsu(crop_bgr: np.ndarray) -> np.ndarray:
    g = _resize_pad(_polarity_fix(cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2GRAY)))
    _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return cv2.cvtColor(b, cv2.COLOR_GRAY2BGR)


def prep_clahe(crop_bgr: np.ndarray) -> np.ndarray:
    g = _resize_pad(_polarity_fix(cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2GRAY)))
    g = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4)).apply(g)
    return cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)


def prep_stretch(crop_bgr: np.ndarray) -> np.ndarray:
    """basic + linear contrast stretch: 1st percentile to black, 99th to white (E016 sweep)."""
    g = _resize_pad(_polarity_fix(cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2GRAY))).astype(np.float32)
    lo, hi = np.percentile(g, [1, 99])
    g = np.clip((g - lo) * 255.0 / max(hi - lo, 1.0), 0, 255).astype(np.uint8)
    return cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)


PREPROCESSORS = {"none": prep_none, "basic": prep_basic, "otsu": prep_otsu, "clahe": prep_clahe,
                 "stretch": prep_stretch}


# ---------- normalisation ----------

def normalize(kind: str, text: str) -> str:
    t = text.strip().replace(" ", "")
    if kind == "amount":
        return re.sub(r"[^0-9,]", "", t.replace(".", ","))
    if kind == "rank":
        t = re.sub(r"[^A-Za-z0-9]", "", t).upper()
        if t in ("IO", "1O", "I0", "LO", "L0"):
            t = "10"
        if t == "0":
            t = "Q"
        return t
    return re.sub(r"[^A-Za-z0-9_]", "", t)


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]
