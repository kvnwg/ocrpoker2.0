import hashlib
import json
from pathlib import Path

import cv2
import numpy
import PIL
import pytest

from ocrbench import calibration as C
from ocrbench import degrade as D
from ocrbench import fixtures as F
from ocrbench import layout as L

PINS = json.loads((Path(__file__).parent / "pins_v0_render.json").read_text())


def _h(a):
    return hashlib.sha256(a.tobytes()).hexdigest()[:16]


def test_table_fixtures_and_degradations_unchanged_since_v0():
    env = PINS["env"]
    if (env["opencv"], env["numpy"], env["pillow"]) != (cv2.__version__, numpy.__version__, PIL.__version__):
        pytest.skip("pins were recorded with other library versions")
    for fid, h in PINS["render"].items():
        assert _h(F.render(int(fid))) == h
    assert _h(D.apply(F.render(7), D.Degradation("t", tilt_deg=30), seed=5)) == PINS["degrade"]["tilt30_seed5_fid7"]
    assert _h(D.apply(F.render(3), D.Degradation("g", glare=1.0), seed=9)) == PINS["degrade"]["glare1_seed9_fid3"]


def test_ladder_regions_fit_and_do_not_overlap():
    regs = L.LADDER_REGIONS
    assert len(regs) == 2 * len(L.LADDER_SIZES)
    for r in regs:
        assert 200 <= r.x and r.x + r.w <= 1390 and 100 <= r.y and r.y + r.h <= 760
    for i, a in enumerate(regs):
        for b in regs[i + 1:]:
            assert a.x + a.w <= b.x or b.x + b.w <= a.x or a.y + a.h <= b.y or b.y + b.h <= a.y


def test_ladder_deterministic_disjoint_pools_and_decodes():
    assert F.spec_for_id(9, "ladder") == F.spec_for_id(9, "ladder")
    assert F.spec_for_id(9, "ladder") != F.spec_for_id(9)
    for fid in range(1000, 1030):
        for k, v in F.ground_truth(fid, "ladder").items():
            if k.endswith("_name"):
                assert not any(w in v for w in F.WORDS_DEV)
    fr = D.apply(F.render(1004, "ladder"), D.Degradation(tilt_deg=30), seed=4)
    cal = C.calibrate(fr)
    assert cal.ok and cal.family == "ladder"
    can = C.warp_to_canonical(fr, cal.H)
    assert F.decode_id_from_canonical(cv2.cvtColor(can, cv2.COLOR_BGR2GRAY)) == 1004
    assert C.calibrate(D.apply(F.render(4), D.Degradation(), seed=1)).family == "table"
    assert L.ladder_size("L17_amount") == 17 and L.ladder_size("pot") is None
