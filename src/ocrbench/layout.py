"""Canonical fixture layout.

Single source of truth shared by fixture rendering, calibration and evaluation.
Coordinates are in canonical fixture pixels (the pixel grid of the rendered fixture).
The fixture is deliberately generic: it is a controlled test card with poker-like
field types (names, amounts, card ranks). It does not imitate any commercial UI.
"""
from __future__ import annotations

from dataclasses import dataclass

CANVAS_W, CANVAS_H = 1600, 900

# Fiducials (ArUco), one per corner: TL, TR, BR, BL. Each fixture family has its own four ids,
# so a camera frame says which family it shows. All families share the canvas, the id strip
# and the test patches.
ARUCO_DICT_NAME = "DICT_4X4_50"
FAMILY_MARKERS = {"table": (0, 1, 2, 3), "ladder": (4, 5, 6, 7)}
MARKER_IDS = FAMILY_MARKERS["table"]
MARKER_SIZE = 140
MARKER_MARGIN = 30
MARKER_QUIET = 20  # white quiet zone around each marker

# Fixture id strip: 2 sync blocks (white, black) + 11 id bits (MSB first) + 1 even-parity bit
ID_BLOCK = 20
ID_ORIGIN = (230, 40)
ID_PAYLOAD_BITS = 11
ID_TOTAL_BLOCKS = 2 + ID_PAYLOAD_BITS + 1
MAX_ID = (1 << ID_PAYLOAD_BITS) - 1

DEV_ID_RANGE = (0, 999)
HELDOUT_ID_RANGE = (1000, 1999)

SEAT_ORIGINS = [(230, 180), (650, 150), (1070, 180), (1070, 600), (650, 630), (230, 600)]
FIELD_W, FIELD_H = 300, 48

CARD_W, CARD_H = 110, 150
CARD_XS = [480, 610, 740, 870, 1000]
CARD_Y = 410
RANK_RECT = (6, 6, 66, 64)   # relative to card
SUIT_RECT = (10, 76, 56, 56)

POT_RECT = (650, 330, 300, 56)

# Test patches (physical-camera measurements)
PATCHES = {
    "ramp": (230, 770, 400, 70),    # 11-step gray ramp: exposure / tonal separation
    "grid": (660, 770, 160, 70),    # 1px stripes: moire sensitivity
    "edge": (850, 770, 160, 70),    # slanted edge: focus / edge rise
    "white": (1040, 770, 160, 70),  # flat white: glare / veiling light
}
RAMP_STEPS = 11
EDGE_ANGLE_DEG = 5.0
EDGE_LOW, EDGE_HIGH = 20, 235


@dataclass(frozen=True)
class Region:
    name: str
    kind: str   # "name" | "amount" | "rank" | "suit"
    x: int
    y: int
    w: int
    h: int
    group: str  # logical record the field belongs to

    @property
    def box(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.w, self.h)


def marker_origin(position: int) -> tuple[int, int]:
    """Top-left corner of the marker at corner position 0..3 (TL, TR, BR, BL).
    For the table family, marker id and position coincide."""
    m, s = MARKER_MARGIN, MARKER_SIZE
    return {
        0: (m, m),
        1: (CANVAS_W - m - s, m),
        2: (CANVAS_W - m - s, CANVAS_H - m - s),
        3: (m, CANVAS_H - m - s),
    }[position]


def marker_position(marker_id: int) -> tuple[str, int] | None:
    """(family, corner position) of an ArUco id, or None if no family uses it."""
    for fam, ids in FAMILY_MARKERS.items():
        if marker_id in ids:
            return fam, ids.index(marker_id)
    return None


def build_regions() -> list[Region]:
    regs: list[Region] = []
    for i, (x, y) in enumerate(SEAT_ORIGINS):
        regs.append(Region(f"seat{i}_name", "name", x, y, FIELD_W, FIELD_H, f"seat{i}"))
        regs.append(Region(f"seat{i}_stack", "amount", x, y + 60, FIELD_W, FIELD_H, f"seat{i}"))
    regs.append(Region("pot", "amount", *POT_RECT, "pot"))
    for i, cx in enumerate(CARD_XS):
        rx, ry, rw, rh = RANK_RECT
        sx, sy, sw, sh = SUIT_RECT
        regs.append(Region(f"board{i}_rank", "rank", cx + rx, CARD_Y + ry, rw, rh, f"board{i}"))
        regs.append(Region(f"board{i}_suit", "suit", cx + sx, CARD_Y + sy, sw, sh, f"board{i}"))
    return regs


REGIONS: list[Region] = build_regions()
# Fields scored by OCR engines. Suit is rendered and labelled but NOT scored: no suit
# recogniser is implemented yet (see LIMITATIONS.md).
SCORED_REGIONS: list[Region] = [r for r in REGIONS if r.kind != "suit"]

# ---------------- small-text ladder family ----------------
# Rows of amounts and names at increasing DejaVu Sans em sizes (canonical px, about x1.2 steps).
# Measures the smallest text an engine reads at a given distance, angle and light.
LADDER_SIZES = (8, 10, 12, 14, 17, 20, 24, 29, 35, 42)
LADDER_X, LADDER_Y0, LADDER_ROW_GAP, LADDER_COL_GAP = 230, 112, 10, 40
DEJAVU_CAP_HEIGHT_EM = 0.729   # digit/cap height of DejaVu Sans as a fraction of the em size


def ladder_row_height(size: int) -> int:
    return round(size * 1.6) + 6


def ladder_amount_w(size: int) -> int:
    return round(size * 7) + 24


def ladder_name_w(size: int) -> int:
    return round(size * 10.5) + 24


def build_ladder_regions() -> list[Region]:
    regs: list[Region] = []
    y = LADDER_Y0
    for s in LADDER_SIZES:
        h, aw, nw = ladder_row_height(s), ladder_amount_w(s), ladder_name_w(s)
        regs.append(Region(f"L{s:02d}_amount", "amount", LADDER_X, y, aw, h, f"size{s:02d}"))
        regs.append(Region(f"L{s:02d}_name", "name", LADDER_X + aw + LADDER_COL_GAP, y, nw, h, f"size{s:02d}"))
        y += h + LADDER_ROW_GAP
    return regs


LADDER_REGIONS: list[Region] = build_ladder_regions()
_FAMILY_REGIONS = {"table": REGIONS, "ladder": LADDER_REGIONS}


def regions(family: str = "table") -> list[Region]:
    return _FAMILY_REGIONS[family]


def scored_regions(family: str = "table") -> list[Region]:
    return SCORED_REGIONS if family == "table" else [r for r in _FAMILY_REGIONS[family] if r.kind != "suit"]


def ladder_size(region_name: str) -> int | None:
    """Em size encoded in a ladder field name such as 'L17_amount'."""
    if region_name.startswith("L") and "_" in region_name:
        try:
            return int(region_name[1:region_name.index("_")])
        except ValueError:
            return None
    return None
