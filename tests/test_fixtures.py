import cv2
import pytest

from ocrbench import fixtures as F
from ocrbench import layout as L


def test_deterministic():
    assert F.spec_for_id(5) == F.spec_for_id(5)
    assert (F.render(5) == F.render(5)).all()
    assert F.spec_for_id(5) != F.spec_for_id(6)


def test_id_roundtrip_all_boundaries():
    for fid in (0, 1, 7, 999, 1000, 1999, L.MAX_ID):
        g = cv2.cvtColor(F.render(fid), cv2.COLOR_BGR2GRAY)
        assert F.decode_id_from_canonical(g) == fid


def test_parity_rejects_corruption():
    g = cv2.cvtColor(F.render(42), cv2.COLOR_BGR2GRAY).copy()
    ox, oy = L.ID_ORIGIN
    i = 5  # flip one payload block
    x = ox + i * L.ID_BLOCK
    g[oy:oy + L.ID_BLOCK, x:x + L.ID_BLOCK] = 255 - g[oy + 5, x + 5]
    assert F.decode_id_from_canonical(g) is None


def test_heldout_text_disjoint_from_dev_words():
    dev = {w for fid in range(0, 200) for k, v in F.spec_for_id(fid).texts.items() if k.endswith("_name")
           for w in F.WORDS_DEV if w in v}
    held = {w for fid in range(1000, 1200) for k, v in F.spec_for_id(fid).texts.items() if k.endswith("_name")
            for w in F.WORDS_HELD if w in v}
    assert not (set(F.WORDS_DEV) & set(F.WORDS_HELD))
    assert dev and held
    for fid in range(1000, 1100):
        for k, v in F.spec_for_id(fid).texts.items():
            if k.endswith("_name"):
                assert not any(w in v for w in F.WORDS_DEV)


def test_board_cards_unique():
    for fid in range(0, 50):
        s = F.spec_for_id(fid).texts
        cards = {(s[f"board{i}_rank"], s[f"board{i}_suit"]) for i in range(5)}
        assert len(cards) == 5


def test_name_fits_field():
    for fid in range(0, 100):
        for k, v in F.spec_for_id(fid).texts.items():
            if k.endswith("_name"):
                assert 1 <= len(v) <= 14
