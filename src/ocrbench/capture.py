"""Image loading (incl. iPhone HEIC + EXIF) and optional live capture adapters.

Primary physical data path: photos/videos taken with the native iPhone Camera app and
transferred as files (full sensor quality, EXIF intact). Live UVC capture (Continuity
Camera, DroidCam, HDMI/UVC grabbers) is supported for later real-time work.
"""
from __future__ import annotations

import json
import platform
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import ExifTags, Image, ImageOps

try:  # optional: iPhone HEIC support
    import pillow_heif  # type: ignore

    pillow_heif.register_heif_opener()
    HEIC = True
except Exception:  # noqa: BLE001
    HEIC = False

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".tif", ".tiff"}
VIDEO_EXT = {".mov", ".mp4", ".m4v"}
_EXIF_KEYS = ["Make", "Model", "LensModel", "ExposureTime", "ISOSpeedRatings", "PhotographicSensitivity",
              "FNumber", "FocalLength", "FocalLengthIn35mmFilm", "BrightnessValue", "SubjectDistance",
              "WhiteBalance", "Flash", "DateTimeOriginal", "Orientation", "PixelXDimension", "PixelYDimension"]


def read_exif(path: Path) -> dict:
    try:
        with Image.open(path) as im:
            ex = im.getexif()
            merged = dict(ex)
            try:
                merged.update(ex.get_ifd(0x8769))  # Exif sub-IFD
            except Exception:  # noqa: BLE001
                pass
    except Exception:  # noqa: BLE001
        return {}
    out = {}
    for tag, val in merged.items():
        name = ExifTags.TAGS.get(tag, str(tag))
        if name in _EXIF_KEYS:
            try:
                out[name] = float(val) if hasattr(val, "numerator") else (val if isinstance(val, (int, str)) else str(val))
            except Exception:  # noqa: BLE001
                out[name] = str(val)
    return out


def load_image(path: Path) -> np.ndarray:
    """Load as BGR uint8 with EXIF orientation applied."""
    path = Path(path)
    if path.suffix.lower() in {".heic", ".heif"} and not HEIC:
        raise RuntimeError("HEIC needs `pip install pillow-heif` (or export photos as JPEG/PNG)")
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def iter_images(root: Path):
    for p in sorted(Path(root).rglob("*")):
        if p.suffix.lower() in IMAGE_EXT and p.is_file():
            yield p


def parse_setup(rel_dir: str) -> dict:
    """Parse a setup folder name such as `dist-40_yaw-15_light-dim` into {dist:'40',...}."""
    out = {}
    for tok in rel_dir.replace("/", "_").split("_"):
        if "-" in tok:
            k, v = tok.split("-", 1)
            out[k] = v
    return out


# ---------------- live capture ----------------

def _backend():
    s = platform.system()
    if s == "Darwin":
        return cv2.CAP_AVFOUNDATION
    if s == "Windows":
        return cv2.CAP_DSHOW
    return cv2.CAP_ANY


def list_devices(max_index: int = 6) -> list[dict]:
    found = []
    for i in range(max_index):
        cap = cv2.VideoCapture(i, _backend())
        if cap.isOpened():
            ok, fr = cap.read()
            found.append({"index": i, "ok": bool(ok), "shape": None if fr is None else list(fr.shape)})
        cap.release()
    return found


def _props(cap) -> dict:
    names = ["FRAME_WIDTH", "FRAME_HEIGHT", "FPS", "AUTOFOCUS", "FOCUS", "AUTO_EXPOSURE", "EXPOSURE", "GAIN",
             "AUTO_WB", "WB_TEMPERATURE", "BRIGHTNESS"]
    return {n: cap.get(getattr(cv2, "CAP_PROP_" + n)) for n in names}


def record_stills(device: int, out_dir: Path, n: int, interval_s: float, width: int = 1920, height: int = 1080,
                  warmup_s: float = 2.0, meta: dict | None = None) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(device, _backend())
    if not cap.isOpened():
        raise RuntimeError(f"cannot open device {device}")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    t_end = time.time() + warmup_s
    while time.time() < t_end:
        cap.read()
    log = out_dir / "capture_log.jsonl"
    with log.open("a") as fh:
        for i in range(n):
            ok, fr = cap.read()
            if not ok:
                fh.write(json.dumps({"i": i, "ok": False}) + "\n")
                continue
            name = f"frame_{i:05d}.png"
            cv2.imwrite(str(out_dir / name), fr)  # lossless
            fh.write(json.dumps({"i": i, "file": name, "t_ns": time.time_ns(), "props": _props(cap), **(meta or {})}) + "\n")
            time.sleep(interval_s)
    cap.release()
    return out_dir


def record_video(device: int, out_path: Path, seconds: float, width: int = 1920, height: int = 1080, fps: float = 30.0) -> Path:
    cap = cv2.VideoCapture(device, _backend())
    if not cap.isOpened():
        raise RuntimeError(f"cannot open device {device}")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = int(cap.get(3)), int(cap.get(4))
    vw = cv2.VideoWriter(str(out_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    ts = []
    t_end = time.time() + seconds
    while time.time() < t_end:
        ok, fr = cap.read()
        if ok:
            vw.write(fr)
            ts.append(time.time_ns())
    vw.release()
    cap.release()
    out_path.with_suffix(".timestamps.json").write_text(json.dumps(ts))
    return out_path


def iter_video_frames(path: Path, every_n: int = 1):
    cap = cv2.VideoCapture(str(path))
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        if i % every_n == 0:
            yield i, fr
        i += 1
    cap.release()
