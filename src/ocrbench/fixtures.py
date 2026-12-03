"""Deterministic controlled display fixtures with ground truth.

A fixture is fully determined by its integer id. Ids 0-999 are the dev split,
1000-1999 the held-out split. The two splits draw names from disjoint word pools,
so held-out text content is never seen during development.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import layout as L

BASE_SEED = 20261203
ASSET_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"

WORDS_DEV = [
    "River", "Fox", "Tilt", "Maple", "Coral", "Ember", "Quartz", "Lunar", "Pixel", "Orbit",
    "Sable", "Cedar", "Nimbus", "Falcon", "Garnet", "Harbor", "Indigo", "Jasper", "Kestrel",
    "Lotus", "Mosaic", "Nova", "Onyx", "Pebble", "Raven", "Summit", "Tundra", "Velvet",
    "Willow", "Zephyr", "Birch", "Cobalt", "Dune", "Echo", "Flint", "Glacier", "Hazel",
    "Iris", "Juniper", "Koala",
]
WORDS_HELD = [
    "Aspen", "Badger", "Cinder", "Dagger", "Eclipse", "Fennel", "Granite", "Heron", "Ivory",
    "Jade", "Kelp", "Lynx", "Marble", "Nectar", "Oasis", "Parrot", "Quill", "Ripple",
    "Saffron", "Thistle", "Umber", "Viper", "Walnut", "Xenon", "Yarrow", "Zinnia", "Acorn",
    "Basalt", "Clover", "Delta", "Elm", "Fjord", "Gecko", "Heath", "Ibis", "Jackal",
    "Kiwi", "Larch", "Mango", "Newt",
]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["s", "h", "d", "c"]
SUIT_GLYPH = {"s": "♠", "h": "♥", "d": "♦", "c": "♣"}


def split_of(fid: int) -> str:
    if L.DEV_ID_RANGE[0] <= fid <= L.DEV_ID_RANGE[1]:
        return "dev"
    if L.HELDOUT_ID_RANGE[0] <= fid <= L.HELDOUT_ID_RANGE[1]:
        return "heldout"
    return "other"


@dataclass(frozen=True)
class FixtureSpec:
    fid: int
    split: str
    theme: str            # "dark" | "light"
    texts: dict           # region name -> ground-truth text (suit fields hold 's','h','d','c')
    family: str = "table"


FAMILIES = tuple(L.FAMILY_MARKERS)


def spec_for_id(fid: int, family: str = "table") -> FixtureSpec:
    if not 0 <= fid <= L.MAX_ID:
        raise ValueError(f"fixture id out of range: {fid}")
    if family == "ladder":
        return _ladder_spec(fid)
    if family != "table":
        raise ValueError(f"unknown fixture family: {family}")
    rng = random.Random(BASE_SEED * 1_000_003 + fid)
    split = split_of(fid)
    words = WORDS_HELD if split == "heldout" else WORDS_DEV
    theme = rng.choice(["dark", "light"])
    texts: dict[str, str] = {}
    for i in range(6):
        w = rng.choice(words)
        tail = rng.choice(["", "_" + str(rng.randrange(1, 100)), str(rng.randrange(1, 1000)), "_" + rng.choice(words)])
        texts[f"seat{i}_name"] = (w + tail)[:14]
        texts[f"seat{i}_stack"] = f"{rng.randrange(50, 1_000_000):,}"
    texts["pot"] = f"{rng.randrange(50, 500_000):,}"
    deck = [(r, s) for r in RANKS for s in SUITS]
    rng.shuffle(deck)
    for i, (r, s) in enumerate(deck[:5]):
        texts[f"board{i}_rank"] = r
        texts[f"board{i}_suit"] = s
    return FixtureSpec(fid, split, theme, texts)


def _ladder_spec(fid: int) -> FixtureSpec:
    # String seed: deterministic across platforms and independent of the table stream.
    rng = random.Random(f"{BASE_SEED}:ladder:{fid}")
    split = split_of(fid)
    words = WORDS_HELD if split == "heldout" else WORDS_DEV
    theme = rng.choice(["dark", "light"])
    texts: dict[str, str] = {}
    for s in L.LADDER_SIZES:
        texts[f"L{s:02d}_amount"] = f"{rng.randrange(1000, 10_000_000):,}"
        texts[f"L{s:02d}_name"] = (rng.choice(words) + str(rng.randrange(10, 1000)))[:10]
    return FixtureSpec(fid, split, theme, texts, family="ladder")


@lru_cache(maxsize=8)
def _font(bold: bool, size: int) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(ASSET_DIR / name), size)


def _paint_patches(img: np.ndarray) -> None:
    x, y, w, h = L.PATCHES["ramp"]
    steps = L.RAMP_STEPS
    for k in range(steps):
        x0 = x + round(k * w / steps)
        x1 = x + round((k + 1) * w / steps)
        img[y:y + h, x0:x1] = round(255 * k / (steps - 1))
    x, y, w, h = L.PATCHES["grid"]
    patch = np.zeros((h, w, 3), np.uint8)
    for xx in range(w // 2):  # left half: vertical 1px stripes
        patch[:, xx] = 255 if xx % 2 else 0
    for yy in range(h):       # right half: horizontal 1px stripes
        patch[yy, w // 2:] = 255 if yy % 2 else 0
    img[y:y + h, x:x + w] = patch
    x, y, w, h = L.PATCHES["edge"]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(L.EDGE_ANGLE_DEG)
    d = (xx + 0.5 - w / 2) * np.cos(a) + (yy + 0.5 - h / 2) * np.sin(a)
    t = np.clip(d + 0.5, 0.0, 1.0)
    val = (L.EDGE_LOW + (L.EDGE_HIGH - L.EDGE_LOW) * t).astype(np.uint8)
    img[y:y + h, x:x + w] = val[..., None]
    x, y, w, h = L.PATCHES["white"]
    img[y:y + h, x:x + w] = 255


def _paint_id(img: np.ndarray, fid: int) -> None:
    bits = [1, 0] + [(fid >> (L.ID_PAYLOAD_BITS - 1 - i)) & 1 for i in range(L.ID_PAYLOAD_BITS)]
    bits.append(sum(bits[2:]) % 2)
    ox, oy = L.ID_ORIGIN
    b = L.ID_BLOCK
    img[oy - 6:oy + b + 6, ox - 6:ox + b * L.ID_TOTAL_BLOCKS + 6] = 128
    for i, bit in enumerate(bits):
        img[oy:oy + b, ox + i * b: ox + (i + 1) * b] = 255 if bit else 0


def decode_id_from_canonical(gray: np.ndarray) -> int | None:
    """Decode the fixture id from a canonical-space grayscale image. None on failure."""
    ox, oy = L.ID_ORIGIN
    b = L.ID_BLOCK
    vals = []
    for i in range(L.ID_TOTAL_BLOCKS):
        cx, cy = ox + i * b + b // 2, oy + b // 2
        vals.append(float(np.median(gray[cy - 4:cy + 4, cx - 4:cx + 4])))
    hi, lo = vals[0], vals[1]
    if hi - lo < 40:
        return None
    thr = (hi + lo) / 2
    bits = [1 if v > thr else 0 for v in vals[2:]]
    payload, parity = bits[:L.ID_PAYLOAD_BITS], bits[L.ID_PAYLOAD_BITS]
    if sum(payload) % 2 != parity:
        return None
    fid = 0
    for bit in payload:
        fid = (fid << 1) | bit
    return fid


def _draw_markers(img: Image.Image, d: ImageDraw.ImageDraw, family: str) -> None:
    """Fiducials with white quiet zones. Marker ids come from the family; positions are shared."""
    dic = cv2.aruco.getPredefinedDictionary(getattr(cv2.aruco, L.ARUCO_DICT_NAME))
    for pos, mid in enumerate(L.FAMILY_MARKERS[family]):
        mx, my = L.marker_origin(pos)
        q = L.MARKER_QUIET
        d.rectangle([mx - q, my - q, mx + L.MARKER_SIZE + q - 1, my + L.MARKER_SIZE + q - 1], fill=(255, 255, 255))
        m = cv2.aruco.generateImageMarker(dic, mid, L.MARKER_SIZE)
        img.paste(Image.fromarray(m).convert("RGB"), (mx, my))


def _theme_colors(theme: str):
    dark = theme == "dark"
    bg = (14, 70, 40) if dark else (232, 232, 232)
    fg = (245, 245, 235) if dark else (20, 20, 20)
    panel = (10, 50, 28) if dark else (250, 250, 250)
    return bg, fg, panel


@lru_cache(maxsize=64)
def render(fid: int, family: str = "table") -> np.ndarray:
    """Render the canonical fixture as a BGR uint8 array (CANVAS_H x CANVAS_W x 3)."""
    if family == "table":
        return _render_table(fid)
    if family == "ladder":
        return _render_ladder(fid)
    raise ValueError(f"unknown fixture family: {family}")


def _render_ladder(fid: int) -> np.ndarray:
    spec = spec_for_id(fid, "ladder")
    bg, fg, panel = _theme_colors(spec.theme)
    img = Image.new("RGB", (L.CANVAS_W, L.CANVAS_H), bg)
    d = ImageDraw.Draw(img)
    _draw_markers(img, d, "ladder")
    for r in L.LADDER_REGIONS:
        size = L.ladder_size(r.name)
        d.rectangle([r.x, r.y, r.x + r.w - 1, r.y + r.h - 1], fill=panel)
        d.text((r.x + 8, r.y + r.h // 2), spec.texts[r.name], font=_font(r.kind == "name", size), fill=fg, anchor="lm")
    arr = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
    _paint_patches(arr)
    _paint_id(arr, fid)
    arr.setflags(write=False)
    return arr


def _render_table(fid: int) -> np.ndarray:
    spec = spec_for_id(fid)
    bg, fg, panel = _theme_colors(spec.theme)
    img = Image.new("RGB", (L.CANVAS_W, L.CANVAS_H), bg)
    d = ImageDraw.Draw(img)
    _draw_markers(img, d, "table")

    for r in L.REGIONS:
        if r.kind in ("name", "amount"):
            d.rectangle([r.x - 6, r.y - 4, r.x + r.w + 5, r.y + r.h + 3], fill=panel)
            font = _font(r.kind == "name", 30 if r.kind == "name" else 32)
            d.text((r.x + r.w // 2, r.y + r.h // 2), spec.texts[r.name], font=font, fill=fg, anchor="mm")
    px, py, pw, ph = L.POT_RECT
    d.text((px - 12, py + ph // 2), "POT", font=_font(True, 22), fill=fg, anchor="rm")

    for i, cx in enumerate(L.CARD_XS):
        d.rounded_rectangle([cx, L.CARD_Y, cx + L.CARD_W, L.CARD_Y + L.CARD_H], radius=10, fill=(252, 252, 252), outline=(60, 60, 60))
        suit = spec.texts[f"board{i}_suit"]
        col = (200, 20, 30) if suit in "hd" else (15, 15, 15)
        rx, ry, rw, rh = L.RANK_RECT
        d.text((cx + rx + rw // 2, L.CARD_Y + ry + rh // 2), spec.texts[f"board{i}_rank"], font=_font(True, 56), fill=col, anchor="mm")
        sx, sy, sw, sh = L.SUIT_RECT
        d.text((cx + sx + sw // 2, L.CARD_Y + sy + sh // 2), SUIT_GLYPH[suit], font=_font(False, 48), fill=col, anchor="mm")

    arr = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)
    _paint_patches(arr)
    _paint_id(arr, fid)
    arr.setflags(write=False)
    return arr


def ground_truth(fid: int, family: str = "table") -> dict[str, str]:
    """Ground truth for scored (non-suit) fields."""
    spec = spec_for_id(fid, family)
    return {r.name: spec.texts[r.name] for r in L.scored_regions(family)}
