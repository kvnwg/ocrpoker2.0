"""Canonical fixture layout.

Single source of truth shared by fixture rendering, calibration and evaluation.
Coordinates are in canonical fixture pixels (the pixel grid of the rendered fixture).
The fixture is deliberately generic: it is a controlled test card with poker-like
field types (names, amounts, card ranks). It does not imitate any commercial UI.
"""
from __future__ import annotations

from dataclasses import dataclass

CANVAS_W, CANVAS_H = 1600, 900

# Fiducials (ArUco), one per corner: TL, TR, BR, BL
ARUCO_DICT_NAME = "DICT_4X4_50"
MARKER_IDS = (0, 1, 2, 3)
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


def marker_origin(marker_id: int) -> tuple[int, int]:
    m, s = MARKER_MARGIN, MARKER_SIZE
    return {
        0: (m, m),
        1: (CANVAS_W - m - s, m),
        2: (CANVAS_W - m - s, CANVAS_H - m - s),
        3: (m, CANVAS_H - m - s),
    }[marker_id]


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
