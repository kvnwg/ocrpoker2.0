"""Pipeline stages (ADR-001 M2): localize -> warp -> identify -> extract -> enhance -> recognize
-> decode. Each stage is small and separately testable, and the geometric stages can be replaced
by an oracle so losses can be attributed to the stage that caused them.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import cv2
import numpy as np
import psutil

from . import calibration as C
from . import fixtures as F
from . import layout as L
from .ocr import get_engine


@dataclass
class Geometry:
    ok: bool
    method: str
    H: np.ndarray | None = None          # image -> canonical
    family: str | None = None
    n_markers: int = 0
    rms_px: float = float("nan")
    metrics: dict = field(default_factory=dict)
    error: str | None = None

    def record(self) -> dict:
        return {"method": self.method, "ok": self.ok, "family": self.family, "n_markers": self.n_markers,
                "rms_px": self.rms_px, "error": self.error, "geometry": self.metrics}


class ArucoLocalizer:
    """Fiducial localizer. On controlled fixtures it doubles as the geometry ground truth for
    scoring marker-free localizers (ADR-001 M3)."""
    name = "aruco"

    def __call__(self, image: np.ndarray) -> Geometry:
        cal = C.calibrate(image)
        return Geometry(cal.ok, self.name, cal.H, cal.family, cal.n_markers, cal.rms_px, cal.metrics, cal.error)


LOCALIZERS = {"aruco": ArucoLocalizer}


def oracle_geometry(H_img2canon: np.ndarray, family: str | None) -> Geometry:
    try:
        metrics = C.geometry_metrics(H_img2canon)
    except np.linalg.LinAlgError:
        return Geometry(False, "oracle", error="singular_oracle_homography")
    return Geometry(True, "oracle", H_img2canon, family, metrics=metrics)


def corner_error_canon_px(H_est: np.ndarray, H_true: np.ndarray) -> dict:
    """Error of an estimated image->canonical homography at the canvas corners, in canonical px:
    take each corner's true image position and map it with the estimate."""
    c = np.array([[[0, 0], [L.CANVAS_W, 0], [L.CANVAS_W, L.CANVAS_H], [0, L.CANVAS_H]]], np.float64)
    img = cv2.perspectiveTransform(c, np.linalg.inv(H_true))
    back = cv2.perspectiveTransform(img, H_est)[0]
    d = np.linalg.norm(back - c[0], axis=1)
    return {"max": float(d.max()), "mean": float(d.mean())}


def warp(image: np.ndarray, geom: Geometry) -> np.ndarray:
    return C.warp_to_canonical(image, geom.H)


def identify(canon_bgr: np.ndarray) -> int | None:
    return F.decode_id_from_canonical(cv2.cvtColor(canon_bgr, cv2.COLOR_BGR2GRAY))


def extract(canon: np.ndarray, region: L.Region) -> np.ndarray:
    return canon[region.y:region.y + region.h, region.x:region.x + region.w]


class Recognizer:
    """Routes each field kind to an engine. Each engine is loaded and warmed once; per-crop
    timings exclude loading."""

    def __init__(self, engine: str, route: dict | None = None):
        self.default = engine
        self.route = dict(route or {})
        self.engines = {n: get_engine(n) for n in sorted({engine, *self.route.values()})}
        self.load_stats: dict = {}

    def check(self) -> None:
        for n, e in self.engines.items():
            ok, msg = e.available()
            if not ok:
                raise RuntimeError(f"{n} unavailable: {msg}")

    def load(self, proc: psutil.Process | None = None) -> None:
        proc = proc or psutil.Process()
        warm = np.full((64, 300, 3), 255, np.uint8)
        for n, e in self.engines.items():
            rss0, t0 = proc.memory_info().rss, time.perf_counter()
            e.load()
            self.load_stats[n] = {"load_s": time.perf_counter() - t0,
                                  "load_rss_delta_mb": (proc.memory_info().rss - rss0) / 1e6,
                                  "version": e.version()}
            for _ in range(3):  # warm-up, excluded from timings (same as v0)
                try:
                    e.recognize(warm, "name")
                except Exception:  # noqa: BLE001
                    pass

    def engine_for(self, kind: str) -> str:
        return self.route.get(kind, self.default)

    def __call__(self, image: np.ndarray, kind: str) -> tuple[str, float, str, float]:
        name = self.engine_for(kind)
        t = time.perf_counter()
        raw, conf = self.engines[name].recognize(image, kind)
        return raw, float(conf), name, (time.perf_counter() - t) * 1e3
