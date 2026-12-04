"""Image-quality measurements taken from the calibrated (canonical-space) image.

All functions operate on grayscale canonical images and use the known test patches in
the fixture, so they are comparable across devices and sessions.
"""
from __future__ import annotations

import cv2
import numpy as np

from . import layout as L


def _patch(gray: np.ndarray, name: str) -> np.ndarray:
    x, y, w, h = L.PATCHES[name]
    return gray[y:y + h, x:x + w].astype(np.float32)


def edge_rise_px(gray: np.ndarray) -> dict:
    """10-90% edge rise (canonical px) and contrast from the slanted-edge patch.

    Ideal antialiased fixture edge is ~0.8 px. Larger = softer (defocus/blur/low resolution).
    """
    p = _patch(gray, "edge")
    h, w = p.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(L.EDGE_ANGLE_DEG)
    d = ((xx + 0.5 - w / 2) * np.cos(a) + (yy + 0.5 - h / 2) * np.sin(a)).ravel()
    v = p.ravel()
    edges = np.arange(-12.0, 12.25, 0.25)
    idx = np.digitize(d, edges) - 1
    ok = (idx >= 0) & (idx < len(edges) - 1)
    sums = np.bincount(idx[ok], weights=v[ok], minlength=len(edges) - 1)
    cnt = np.bincount(idx[ok], minlength=len(edges) - 1)
    esf = np.where(cnt > 0, sums / np.maximum(cnt, 1), np.nan)
    centers = edges[:-1] + 0.125
    lo = np.nanmean(esf[centers < -7])
    hi = np.nanmean(esf[centers > 7])
    contrast = float(hi - lo)
    if not np.isfinite(contrast) or abs(contrast) < 20:
        return {"edge_rise_px": float("nan"), "edge_contrast": contrast}
    norm = (esf - lo) / (hi - lo)
    good = np.isfinite(norm)
    c, n = centers[good], norm[good]

    def cross(level: float) -> float:
        i = np.where((n[:-1] < level) & (n[1:] >= level))[0]
        if len(i) == 0:
            return float("nan")
        i = i[0]
        return float(c[i] + (level - n[i]) * (c[i + 1] - c[i]) / (n[i + 1] - n[i] + 1e-9))

    return {"edge_rise_px": cross(0.9) - cross(0.1), "edge_contrast": contrast}


def ramp_stats(gray: np.ndarray) -> dict:
    """Tonal separation from the 11-step ramp. Fewer distinguishable steps = clipped exposure."""
    p = _patch(gray, "ramp")
    h, w = p.shape
    sw = w / L.RAMP_STEPS
    means = []
    for k in range(L.RAMP_STEPS):
        x0, x1 = int(k * sw + 0.2 * sw), int((k + 1) * sw - 0.2 * sw)
        means.append(float(p[int(0.2 * h):int(0.8 * h), x0:x1].mean()))
    diffs = np.diff(means)
    return {
        "ramp_distinguishable_steps": int(1 + np.sum(diffs >= 4.0)),
        "ramp_black_level": means[0],
        "ramp_white_level": means[-1],
    }


def moire_rms(gray: np.ndarray) -> dict:
    """RMS amplitude (gray levels) in the low-frequency band of the 1-px stripe patch.

    The ideal stripe energy sits near Nyquist. Energy appearing at low frequency is aliasing
    (moire beating). Also returns residual stripe contrast.
    """
    p = _patch(gray, "grid")
    h, w = p.shape
    halves = [p[:, 4:w // 2 - 4], p[4:h - 4, w // 2 + 4:w - 4]]
    best = 0.0
    contrast = []
    for q in halves:
        q = q - q.mean()
        win = np.outer(np.hanning(q.shape[0]), np.hanning(q.shape[1])).astype(np.float32)
        F = np.fft.fftshift(np.fft.fft2(q * win))
        fy = np.fft.fftshift(np.fft.fftfreq(q.shape[0]))[:, None]
        fx = np.fft.fftshift(np.fft.fftfreq(q.shape[1]))[None, :]
        r = np.sqrt(fx ** 2 + fy ** 2)
        band = (r > 0.02) & (r < 0.15)
        energy = np.sum(np.abs(F[band]) ** 2) / (q.size * np.sum(win ** 2))
        best = max(best, float(np.sqrt(energy)))
        contrast.append(float(q.std()))
    return {"moire_lowfreq_rms": best, "grid_residual_contrast": float(np.mean(contrast))}


def vs_reference(gray: np.ndarray, ref_gray: np.ndarray) -> dict:
    """Glare / veiling light against the known fixture (controlled displays only)."""
    g = gray.astype(np.float32)
    r = ref_gray.astype(np.float32)
    mask = np.ones_like(g, bool)
    x, y, w, h = L.PATCHES["white"]
    mask[y:y + h, x:x + w] = False   # white patch saturates under any gain
    excess = g - r
    return {
        "glare_fraction": float(np.mean((excess > 60) & mask)),
        "mae_vs_reference": float(np.mean(np.abs(excess))),
        "mean_luma": float(g.mean()),
        "clipped_high_fraction": float(np.mean(g >= 250)),
        "clipped_low_fraction": float(np.mean(g <= 5)),
    }


def _edge_width(crop: np.ndarray) -> float:
    """Edge width (canonical px) of the text in a crop: step height / steepest gradient.

    For a step blurred to a 10-90% rise of w px, the peak gradient is about height / (0.8 w) for a
    Gaussian-like blur, so height / peak gradient tracks w up to a constant. Height is the p95-p5
    spread; the peak gradient is the 99th percentile of the Sobel magnitude, so a few noisy pixels do
    not decide it. Strokes thinner than the blur lose height and gradient together, so the ratio stays
    usable on small text."""
    c = crop.astype(np.float32)
    lo, hi = np.percentile(c, [5, 95])
    height = float(hi - lo)
    if height < 20:
        return float("nan")
    gx = cv2.Sobel(c, cv2.CV_32F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(c, cv2.CV_32F, 0, 1, ksize=3) / 8.0
    g = np.sqrt(gx * gx + gy * gy)
    peak = float(np.percentile(g, 99))
    return height / peak if peak > 0 else float("nan")


def text_sharpness(gray: np.ndarray, family: str = "table", px_per_canon: float | None = None,
                   min_em: int = 20) -> dict:
    """Sharpness measured on the text itself (E016), not on the card border or test patches.

    Median edge width over the scored text regions (ladder: sizes >= min_em only, so unreadable tiny
    text does not dominate). `text_edge_width_cam_px` converts it to camera pixels (canonical width x
    camera px per canonical px): a sharp capture is about 1-2 camera px at any distance, a soft one more."""
    from .layout import ladder_size, scored_regions
    widths = []
    for r in scored_regions(family):
        size = ladder_size(r.name)
        if size is not None and size < min_em:
            continue
        crop = gray[r.y:r.y + r.h, r.x:r.x + r.w]
        if crop.size:
            w = _edge_width(crop)
            if np.isfinite(w):
                widths.append(w)
    canon = float(np.median(widths)) if widths else float("nan")
    out = {"text_edge_width_px": canon, "text_regions_measured": len(widths)}
    if px_per_canon:
        out["text_edge_width_cam_px"] = canon * float(px_per_canon)
    return out


def frame_quality(canon_bgr: np.ndarray, ref_bgr: np.ndarray | None = None, family: str | None = None,
                  px_per_canon: float | None = None) -> dict:
    gray = cv2.cvtColor(canon_bgr, cv2.COLOR_BGR2GRAY)
    out: dict = {}
    out.update(edge_rise_px(gray))
    out.update(ramp_stats(gray))
    out.update(moire_rms(gray))
    if family is not None:
        out.update(text_sharpness(gray, family, px_per_canon))
        if ref_bgr is not None:
            ref = text_sharpness(cv2.cvtColor(ref_bgr, cv2.COLOR_BGR2GRAY), family)["text_edge_width_px"]
            out["text_edge_width_ref_px"] = ref
            out["text_softness_vs_ref"] = canon_ratio(out["text_edge_width_px"], ref)
    if ref_bgr is not None:
        out.update(vs_reference(gray, cv2.cvtColor(ref_bgr, cv2.COLOR_BGR2GRAY)))
    return out


def canon_ratio(a: float, b: float) -> float:
    return float(a / b) if b and np.isfinite(a) and np.isfinite(b) else float("nan")


def sequence_stability(values: list[float], min_step: float) -> dict:
    """Autofocus/exposure hunting from a time series on a static scene.

    A hunting event is a reversal of direction where both adjacent moves exceed `min_step`.
    """
    v = np.asarray([x for x in values if np.isfinite(x)], np.float64)
    if len(v) < 3:
        return {"n": int(len(v)), "cv": float("nan"), "hunting_events": 0, "range": float("nan")}
    d = np.diff(v)
    events = 0
    for a, b in zip(d[:-1], d[1:]):
        if abs(a) > min_step and abs(b) > min_step and a * b < 0:
            events += 1
    return {
        "n": int(len(v)),
        "cv": float(v.std() / (abs(v.mean()) + 1e-9)),
        "hunting_events": int(events),
        "range": float(v.max() - v.min()),
    }
