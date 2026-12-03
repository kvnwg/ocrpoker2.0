"""Fiducial-based calibration: camera frame -> canonical fixture space.

Independent of recognition and evaluation. Reports geometry metrics so perspective
distortion is measured, not assumed.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np

from . import layout as L

_MIN_MARKERS = 3


@dataclass
class Calibration:
    ok: bool
    H: np.ndarray | None = None          # image -> canonical
    n_markers: int = 0
    rms_px: float = float("nan")         # residual of marker corners, canonical px
    metrics: dict = field(default_factory=dict)
    error: str | None = None


_detector = None


def _get_detector():
    global _detector
    if _detector is None:
        dic = cv2.aruco.getPredefinedDictionary(getattr(cv2.aruco, L.ARUCO_DICT_NAME))
        p = cv2.aruco.DetectorParameters()
        p.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
        p.adaptiveThreshWinSizeMax = 63
        _detector = cv2.aruco.ArucoDetector(dic, p)
    return _detector


def _canon_corners(mid: int) -> np.ndarray:
    ox, oy = L.marker_origin(mid)
    s = L.MARKER_SIZE
    return np.array([[ox, oy], [ox + s, oy], [ox + s, oy + s], [ox, oy + s]], np.float32)


def detect_markers(frame_bgr: np.ndarray) -> dict[int, np.ndarray]:
    gray = frame_bgr if frame_bgr.ndim == 2 else cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = _get_detector().detectMarkers(gray)
    found: dict[int, np.ndarray] = {}
    if ids is None:
        return found
    for c, i in zip(corners, ids.flatten()):
        if int(i) in L.MARKER_IDS:
            found[int(i)] = c.reshape(4, 2).astype(np.float32)
    return found


def _quad_area(q: np.ndarray) -> float:
    x, y = q[:, 0], q[:, 1]
    return 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))


def geometry_metrics(H_img2canon: np.ndarray) -> dict:
    """Perspective metrics derived from the fitted homography."""
    Hinv = np.linalg.inv(H_img2canon)
    cw, ch = L.CANVAS_W, L.CANVAS_H
    quad = cv2.perspectiveTransform(np.array([[[0, 0], [cw, 0], [cw, ch], [0, ch]]], np.float32), Hinv)[0]
    tl, tr, br, bl = quad
    top, bottom = np.linalg.norm(tr - tl), np.linalg.norm(br - bl)
    left, right = np.linalg.norm(bl - tl), np.linalg.norm(br - tr)
    ang = []
    for a, b, c in ((bl, tl, tr), (tl, tr, br), (tr, br, bl), (br, bl, tl)):
        v1, v2 = a - b, c - b
        cosang = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
        ang.append(np.degrees(np.arccos(np.clip(cosang, -1, 1))))
    area = _quad_area(quad)
    return {
        "px_per_canvas_px": float(np.sqrt(area / (cw * ch))),
        "keystone_h": float(top / bottom),
        "keystone_v": float(left / right),
        "aspect_ratio_error": float(((top + bottom) / (left + right)) / (cw / ch) - 1.0),
        "max_corner_angle_dev_deg": float(max(abs(a - 90.0) for a in ang)),
    }


def calibrate(frame_bgr: np.ndarray) -> Calibration:
    found = detect_markers(frame_bgr)
    n = len(found)
    if n < _MIN_MARKERS:
        return Calibration(False, n_markers=n, error=f"markers_found={n}<{_MIN_MARKERS}")
    src = np.concatenate([found[i] for i in sorted(found)]).astype(np.float64)
    dst = np.concatenate([_canon_corners(i) for i in sorted(found)]).astype(np.float64)
    H, _ = cv2.findHomography(src, dst, 0)
    if H is None or not np.isfinite(H).all():
        return Calibration(False, n_markers=n, error="homography_failed")
    proj = cv2.perspectiveTransform(src.reshape(-1, 1, 2), H).reshape(-1, 2)
    rms = float(np.sqrt(np.mean(np.sum((proj - dst) ** 2, axis=1))))
    try:
        metrics = geometry_metrics(H)
    except np.linalg.LinAlgError:
        return Calibration(False, n_markers=n, error="singular_homography")
    metrics["marker_size_px"] = float(np.mean([np.sqrt(_quad_area(c)) for c in found.values()]))
    return Calibration(True, H=H, n_markers=n, rms_px=rms, metrics=metrics)


def warp_to_canonical(frame_bgr: np.ndarray, H: np.ndarray) -> np.ndarray:
    """Warp to canonical space. Pre-blur when the camera oversamples, to limit aliasing."""
    scale = np.sqrt(abs(np.linalg.det(np.linalg.inv(H)[:2, :2])))
    src = frame_bgr
    if scale > 1.5:
        src = cv2.GaussianBlur(frame_bgr, (0, 0), 0.5 * scale)
    return cv2.warpPerspective(src, H, (L.CANVAS_W, L.CANVAS_H), flags=cv2.INTER_LINEAR)
