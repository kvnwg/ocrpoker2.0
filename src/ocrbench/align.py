"""Align an iPhone video of a screen with a screen recording of the same screen (RESEARCH_LOG E023).

Protocol: at the start and at the end of a recording, `ocrbench sync-screen` shows a full-screen grid of
ArUco markers (ids 10+, never used by fixture cards) followed by black/white flashes. Both recordings see
both. From that:
- time: the flash edges give a linear map t_camera = a * t_screen + b (offset plus clock drift);
- space: the marker grid gives a homography camera px -> screen-recording px, measured at the start and
  at the end; their disagreement is the tripod-movement check.
With both, every camera frame can be warped into screen-recording pixels next to the matching clean frame,
which is what automatic labelling needs. This module only aligns; it reads no text.
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import cv2
import numpy as np

GRID_ID0 = 10
GRID_COLS, GRID_ROWS = 6, 4
CALIB_SECONDS = 3.0
FLASHES = 3
FLASH_SECONDS = 0.4


# ---------- the sync screen ----------

def grid_image(w: int, h: int) -> np.ndarray:
    """White screen with a GRID_COLS x GRID_ROWS grid of ArUco markers spread over the whole screen."""
    dic = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    img = np.full((h, w, 3), 255, np.uint8)
    cell_w, cell_h = w / GRID_COLS, h / GRID_ROWS
    s = int(min(cell_w, cell_h) * 0.6)
    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            mid = GRID_ID0 + r * GRID_COLS + c
            m = cv2.aruco.generateImageMarker(dic, mid, s)
            x0 = int((c + 0.5) * cell_w - s / 2)
            y0 = int((r + 0.5) * cell_h - s / 2)
            img[y0:y0 + s, x0:x0 + s] = m[..., None]
    return img


def sync_sequence(w: int, h: int, calib_s: float = CALIB_SECONDS, flashes: int = FLASHES,
                  flash_s: float = FLASH_SECONDS) -> list:
    """[(image, seconds)]: grid, then `flashes` black/white pairs, ending on black."""
    black = np.zeros((h, w, 3), np.uint8)
    white = np.full((h, w, 3), 255, np.uint8)
    seq = [(grid_image(w, h), calib_s)]
    for _ in range(flashes):
        seq += [(black, flash_s), (white, flash_s)]
    seq.append((black, flash_s))
    return seq


def run_sync_screen(screen: tuple, log_path: Path | None = None) -> None:
    win = "ocrbench-sync"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    events = []
    for img, secs in sync_sequence(*screen):
        cv2.imshow(win, img)
        events.append({"t_ns": time.time_ns(), "mean": int(img.mean())})
        cv2.waitKey(max(1, int(secs * 1000)))
    cv2.destroyAllWindows()
    if log_path:
        Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "a") as fh:
            fh.write(json.dumps({"sync_screen": events, "screen": list(screen)}) + "\n")


# ---------- reading videos ----------

def brightness_series(path, step: int = 1, max_side: int = 160) -> tuple:
    """(times_s, mean gray 0..255) for every `step`-th frame, using the container timestamps."""
    cap = cv2.VideoCapture(str(path))
    ts, vals, i = [], [], 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if i % step == 0:
            t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
            ok, fr = cap.retrieve()
            if not ok:
                break
            g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
            f = max_side / max(g.shape)
            if f < 1:
                g = cv2.resize(g, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            ts.append(t)
            vals.append(float(g.mean()))
        i += 1
    cap.release()
    return np.array(ts), np.array(vals)


def frame_at(path, t_s: float) -> np.ndarray | None:
    cap = cv2.VideoCapture(str(path))
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, t_s * 1000.0))
    ok, fr = cap.read()
    cap.release()
    return fr if ok else None


# ---------- time ----------

def flash_edges(ts: np.ndarray, vals: np.ndarray, burst_gap_s: float = 3.0) -> list:
    """Bursts of black/white transitions: [[(t, +1 rising | -1 falling), ...], ...].
    States use robust levels of this video, so a camera's grey 'black' still counts as black."""
    lo, hi = np.percentile(vals, 1), np.percentile(vals, 99)
    rng = max(hi - lo, 1e-6)
    state = np.where(vals < lo + 0.25 * rng, -1, np.where(vals > hi - 0.25 * rng, 1, 0))
    edges, last = [], 0
    for t, s in zip(ts, state):
        if s == 0:
            continue
        if last != 0 and s != last:
            edges.append((float(t), int(s)))
        last = s
    bursts, cur = [], []
    for e in edges:
        if cur and e[0] - cur[-1][0] > burst_gap_s:
            bursts.append(cur)
            cur = []
        cur.append(e)
    if cur:
        bursts.append(cur)
    need = 2 * FLASHES      # black->white and white->black inside the flashes
    return [b for b in bursts if len(b) >= need]


def _flash_part(burst: list) -> list:
    """The last 2*FLASHES edges of a burst are the flashes (the grid->black edge, if seen, comes first)."""
    return burst[-2 * FLASHES:]


def fit_time(screen_bursts: list, camera_bursts: list) -> dict:
    """Least-squares t_camera = a * t_screen + b over matched flash edges of the first and last bursts."""
    pairs = []
    for sb, cb in ((screen_bursts[0], camera_bursts[0]), (screen_bursts[-1], camera_bursts[-1])):
        s, c = _flash_part(sb), _flash_part(cb)
        if [d for _, d in s] != [d for _, d in c]:
            raise ValueError("flash edge pattern differs between the recordings")
        pairs += [(ts, tc) for (ts, _), (tc, _) in zip(s, c)]
    pairs = sorted(set(pairs))
    x = np.array([p[0] for p in pairs])
    y = np.array([p[1] for p in pairs])
    if len(screen_bursts) >= 2 and len(camera_bursts) >= 2 and np.ptp(x) > 10:
        a, b = np.polyfit(x, y, 1)
    else:
        a, b = 1.0, float(np.median(y - x))
    resid = y - (a * x + b)
    return {"a": float(a), "b": float(b), "n_edges": len(pairs), "resid_ms_max": float(np.abs(resid).max() * 1e3)}


# ---------- space ----------

def grid_corners(img: np.ndarray) -> dict:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    det = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50),
                                  cv2.aruco.DetectorParameters())
    corners, ids, _ = det.detectMarkers(gray)
    out = {}
    if ids is not None:
        for c, i in zip(corners, ids.flatten()):
            if GRID_ID0 <= i < GRID_ID0 + GRID_COLS * GRID_ROWS:
                out[int(i)] = c.reshape(4, 2)
    return out


def fit_homography(cam_img: np.ndarray, scr_img: np.ndarray) -> dict:
    """Camera px -> screen-recording px from the shared grid markers."""
    a, b = grid_corners(cam_img), grid_corners(scr_img)
    common = sorted(set(a) & set(b))
    if len(common) < 4:
        raise ValueError(f"only {len(common)} grid markers seen in both recordings (need 4)")
    src = np.concatenate([a[i] for i in common]).astype(np.float32)
    dst = np.concatenate([b[i] for i in common]).astype(np.float32)
    H, inl = cv2.findHomography(src, dst, cv2.RANSAC, 3.0)
    err = np.linalg.norm(cv2.perspectiveTransform(src[None], H)[0] - dst, axis=1)
    return {"H": H, "n_markers": len(common), "rms_px": float(np.sqrt((err ** 2).mean())),
            "inliers": int(inl.sum())}


def homography_drift_px(H1: np.ndarray, H2: np.ndarray, w: int, h: int) -> float:
    """Largest disagreement, in screen px, between two camera->screen maps over a grid of screen points."""
    xs, ys = np.meshgrid(np.linspace(0, w, 9), np.linspace(0, h, 9))
    pts = np.stack([xs.ravel(), ys.ravel()], 1).astype(np.float64)[None]
    back = cv2.perspectiveTransform(pts, np.linalg.inv(H1))      # screen -> camera with the first map
    again = cv2.perspectiveTransform(back, H2)[0]               # camera -> screen with the second
    return float(np.linalg.norm(again - pts[0], axis=1).max())


# ---------- the whole alignment ----------

@dataclass
class Alignment:
    camera: str
    screen: str
    time: dict
    screen_size: list
    H_start: list
    H_end: list | None
    start: dict
    end: dict | None
    drift_px: float | None
    notes: list = field(default_factory=list)

    def H(self) -> np.ndarray:
        return np.array(self.H_start)

    def camera_time(self, t_screen: float) -> float:
        return self.time["a"] * t_screen + self.time["b"]

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=1)

    @staticmethod
    def load(path) -> "Alignment":
        return Alignment(**json.loads(Path(path).read_text()))


def align(camera_path, screen_path, step: int = 1, grid_before_s: float = 1.0) -> Alignment:
    ts_s, v_s = brightness_series(screen_path, step)
    ts_c, v_c = brightness_series(camera_path, step)
    b_s, b_c = flash_edges(ts_s, v_s), flash_edges(ts_c, v_c)
    if not b_s or not b_c:
        raise ValueError(f"sync flashes not found (screen bursts {len(b_s)}, camera bursts {len(b_c)})")
    notes = []
    if len(b_s) < 2 or len(b_c) < 2:
        notes.append("only one sync burst found: no end check of timing drift or tripod movement")
    tm = fit_time(b_s, b_c)

    def H_at(burst_s):
        t_scr = _flash_part(burst_s)[0][0] - grid_before_s
        scr = frame_at(screen_path, t_scr)
        cam = frame_at(camera_path, tm["a"] * t_scr + tm["b"])
        return fit_homography(cam, scr), scr.shape

    start, shape = H_at(b_s[0])
    end = H_at(b_s[-1])[0] if len(b_s) >= 2 and len(b_c) >= 2 else None
    drift = homography_drift_px(start["H"], end["H"], shape[1], shape[0]) if end else None
    if drift is not None and drift > 2.0:
        notes.append(f"camera moved: start and end maps differ by up to {drift:.1f} screen px")
    pack = lambda d: {k: v for k, v in d.items() if k != "H"}  # noqa: E731
    return Alignment(str(camera_path), str(screen_path), tm, [shape[1], shape[0]],
                     start["H"].tolist(), end["H"].tolist() if end else None, pack(start),
                     pack(end) if end else None, drift, notes)


def camera_to_screen(cam_frame: np.ndarray, al: Alignment) -> np.ndarray:
    w, h = al.screen_size
    return cv2.warpPerspective(cam_frame, al.H(), (w, h), flags=cv2.INTER_CUBIC)
