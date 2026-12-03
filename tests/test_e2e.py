import json
import shutil

import cv2
import pytest

from ocrbench import dataset as DS
from ocrbench import degrade as D
from ocrbench import evaluate as E
from ocrbench import fixtures as F
from ocrbench.ocr import get_engine
from test_dataset import BASE

pytestmark = [pytest.mark.ocr,
              pytest.mark.skipif(not get_engine("tesseract").available()[0], reason="tesseract missing")]


def test_clean_regression_floor():
    """Regression floor on SIMULATED clean frames; guards against pipeline breakage, not a physical claim."""
    from pathlib import Path
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        s = E.run_sim_benchmark("tesseract", [0, 1, 2], [("clean", D.Degradation())], E.EvalParams(), Path(t) / "r", Path(t))
    assert s["overall"]["calib_fail_rate"] == 0
    assert s["overall"]["char_acc"] > 0.95
    assert s["overall"]["exact_match"] > 0.85
    assert "SIMULATED" in s["disclaimer"]


def test_session_eval_end_to_end(tmp_path):
    from ocrbench.session_eval import run_session_eval
    src = tmp_path / "src" / "dist-40_yaw-15"
    src.mkdir(parents=True)
    for fid in (1000, 1001):
        cv2.imwrite(str(src / f"f{fid}.png"), D.apply(F.render(fid), D.Degradation(tilt_deg=15), seed=fid))
    root = tmp_path / "ds"
    DS.ingest(tmp_path / "src", root / "physical", {**BASE, "session_id": "e2e"})
    DS.assign_split(root, "e2e", "val")
    s = run_session_eval("tesseract", root / "physical" / "e2e", E.EvalParams(), tmp_path / "out", root)
    assert s["run"]["capture_source"] == "physical-controlled-fixture"
    assert s["overall"]["n_frames"] == 2
    assert "dist-40_yaw-15" in s["per_condition"]
    assert s["overall"]["char_acc"] > 0.9
