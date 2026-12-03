"""SIMULATED camera degradations.

Everything produced here is synthetic. Results obtained from these frames must never be
reported as physical-camera or platform accuracy. They exist to (a) test the harness
without a device and (b) give a controlled, reproducible stress axis per artefact.
"""
from __future__ import annotations

import random
from dataclasses import asdict, dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class Degradation:
    name: str = "clean"
    tilt_deg: float = 0.0       # yaw; pitch is 0.4 * tilt
    glare: float = 0.0          # 0..1 specular blob + veiling haze
    moire: float = 0.0          # 0..1 LCD subpixel-grid contrast before resampling
    blur_sigma: float = 0.0     # px, in camera frame
    exposure_ev: float = 0.0    # stops
    noise_sigma: float = 0.0    # gray levels
    jpeg_quality: int = 0       # 0 = off
    scale: float = 0.75         # fixture-to-camera-frame scale
    out_w: int = 1920
    out_h: int = 1080

    def to_dict(self) -> dict:
        return asdict(self)


def _homography(w: int, h: int, d: Degradation, rng: random.Random) -> np.ndarray:
    f = 1500.0
    yaw = np.deg2rad(d.tilt_deg)
    pitch = np.deg2rad(d.tilt_deg * 0.4)
    roll = np.deg2rad(rng.uniform(-1.0, 1.0))
    cy, sy = np.cos(yaw), np.sin(yaw)
    cp, sp = np.cos(pitch), np.sin(pitch)
    cr, sr = np.cos(roll), np.sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    R = Rz @ Rx @ Ry
    src = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)
    pts = []
    for x, y in src:
        P = R @ np.array([(x - w / 2) * d.scale, (y - h / 2) * d.scale, 0.0])
        Z = P[2] + f
        # The `* 0` term is inert but consumes one rng draw per corner. Removing it would change
        # every simulated frame and break reproduction of the v0 goldens, so it stays.
        pts.append([f * P[0] / Z + d.out_w / 2 + rng.uniform(-15, 15) * 0 , f * P[1] / Z + d.out_h / 2])
    dx, dy = rng.uniform(-20, 20), rng.uniform(-20, 20)
    dst = np.array(pts, np.float32) + np.array([dx, dy], np.float32)
    return cv2.getPerspectiveTransform(src, dst)


def apply(fixture_bgr: np.ndarray, d: Degradation, seed: int = 0) -> np.ndarray:
    """Return a simulated camera frame (BGR uint8, out_h x out_w)."""
    return apply_with_geometry(fixture_bgr, d, seed)[0]


def apply_with_geometry(fixture_bgr: np.ndarray, d: Degradation, seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Simulated camera frame plus the true homography fixture -> frame (the geometry oracle)."""
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    h, w = fixture_bgr.shape[:2]
    img = fixture_bgr.astype(np.float32)

    if d.moire > 0:
        gain = np.ones((h, w), np.float32)
        gain[:, 2::3] -= 0.6 * d.moire
        gain[2::3, :] -= 0.6 * d.moire
        img *= gain[..., None]

    H = _homography(w, h, d, rng)
    frame = cv2.warpPerspective(img, H, (d.out_w, d.out_h), flags=cv2.INTER_LINEAR,
                                borderMode=cv2.BORDER_CONSTANT, borderValue=(28, 28, 28))

    if d.glare > 0:
        quad = cv2.perspectiveTransform(np.array([[[0, 0], [w, 0], [w, h], [0, h]]], np.float32), H)[0]
        cx = rng.uniform(quad[:, 0].min() + 0.25 * np.ptp(quad[:, 0]), quad[:, 0].max() - 0.25 * np.ptp(quad[:, 0]))
        cy = rng.uniform(quad[:, 1].min() + 0.25 * np.ptp(quad[:, 1]), quad[:, 1].max() - 0.25 * np.ptp(quad[:, 1]))
        sx, sy = rng.uniform(90, 180), rng.uniform(60, 120)
        yy, xx = np.mgrid[0:d.out_h, 0:d.out_w].astype(np.float32)
        blob = np.exp(-(((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2) / 2)
        frame += (d.glare * 300.0 * blob)[..., None]
        frame += d.glare * 35.0

    if d.blur_sigma > 0:
        frame = cv2.GaussianBlur(frame, (0, 0), d.blur_sigma)

    if d.exposure_ev != 0:
        lin = (np.clip(frame, 0, 255) / 255.0) ** 2.2 * (2.0 ** d.exposure_ev)
        frame = 255.0 * np.clip(lin, 0, 1) ** (1 / 2.2)

    if d.noise_sigma > 0:
        frame += nrng.normal(0, d.noise_sigma, frame.shape).astype(np.float32)

    out = np.clip(frame, 0, 255).astype(np.uint8)
    if d.jpeg_quality > 0:
        ok, buf = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, int(d.jpeg_quality)])
        out = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    return out, H


# Single-axis sweeps. Level 0 is always the clean reference.
SWEEPS: dict[str, list[Degradation]] = {
    "clean": [Degradation("clean")],
    "tilt": [Degradation(f"tilt{t}", tilt_deg=t) for t in (15, 30, 45)],
    "glare": [Degradation(f"glare{g}", glare=g) for g in (0.3, 0.6, 1.0)],
    "moire": [Degradation(f"moire{m}", moire=m) for m in (0.3, 0.6, 1.0)],
    "blur": [Degradation(f"blur{b}", blur_sigma=b) for b in (1.0, 2.0, 3.5)],
    "exposure": [Degradation(f"ev{e:+}", exposure_ev=e) for e in (-2.0, -1.0, 1.0)],
    "jpeg": [Degradation(f"jpeg{q}", jpeg_quality=q) for q in (60, 30, 10)],
    "smallscale": [Degradation(f"scale{s}", scale=s) for s in (0.5, 0.35, 0.25)],
}


def all_conditions() -> list[tuple[str, Degradation]]:
    out = []
    for axis, items in SWEEPS.items():
        for item in items:
            out.append((axis, item))
    return out
