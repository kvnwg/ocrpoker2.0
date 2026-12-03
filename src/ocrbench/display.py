"""Controlled display fixtures: show them on a screen, or export them as images.

Pixel-exact display (scale 1.0, centred) is the default so the fixture's pixel grid is known;
that is what makes the moire patch meaningful. Every shown fixture is logged.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import cv2
import numpy as np

from . import fixtures as F
from . import layout as L


def export_fixtures(ids: list[int], out_dir: Path) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for fid in ids:
        cv2.imwrite(str(out_dir / f"fixture_{fid:04d}.png"), F.render(fid))
        manifest[fid] = {"split": F.split_of(fid), "theme": F.spec_for_id(fid).theme, "truth": F.ground_truth(fid)}
    (out_dir / "fixtures_manifest.json").write_text(json.dumps(manifest, indent=1))
    return out_dir


def _compose(fid: int, screen_w: int, screen_h: int, scale: float) -> np.ndarray:
    fx = F.render(fid)
    if scale != 1.0:
        fx = cv2.resize(fx, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    canvas = np.zeros((screen_h, screen_w, 3), np.uint8)
    h, w = fx.shape[:2]
    if w > screen_w or h > screen_h:
        raise ValueError(f"fixture {w}x{h} larger than screen {screen_w}x{screen_h}; lower --scale")
    y0, x0 = (screen_h - h) // 2, (screen_w - w) // 2
    canvas[y0:y0 + h, x0:x0 + w] = fx
    return canvas


def run_display(ids: list[int], seconds: float, screen: tuple[int, int], scale: float, log_path: Path,
                fullscreen: bool = True, manual: bool = False) -> None:
    win = "ocrbench-fixture"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    if fullscreen:
        cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a") as fh:
        for fid in ids:
            cv2.imshow(win, _compose(fid, *screen, scale))
            fh.write(json.dumps({"t_ns": time.time_ns(), "fid": fid, "screen": list(screen), "scale": scale}) + "\n")
            fh.flush()
            if manual:
                key = cv2.waitKey(0)
            else:
                key = cv2.waitKey(int(seconds * 1000))
            if key in (27, ord("q")):
                break
    cv2.destroyAllWindows()
