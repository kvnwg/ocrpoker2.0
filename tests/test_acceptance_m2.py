"""M2 acceptance: staged pipeline with oracle injection, shared grammar, engine variants.

The OCR-backed checks run real engines and are marked `ocr`. Exact reproduction of the v0
golden predictions is only expected in the environment that produced them (same OpenCV and
engine versions); elsewhere that check is skipped, not failed."""
import json
from pathlib import Path

import cv2
import numpy as np
import pytest

from ocrbench import calibration as C
from ocrbench import degrade as D
from ocrbench import fixtures as F
from ocrbench import grammar as G
from ocrbench import metrics as M
from ocrbench import pipeline as P
from ocrbench import samples as S
from ocrbench import store
from ocrbench.ocr import ENGINES, get_engine
from ocrbench.ocr.base import OCREngine
from ocrbench.stages import corner_error_canon_px

RUNS = Path(__file__).resolve().parents[1] / "results" / "runs"
SUBSET = ("clean", "tilt45", "glare1.0", "blur3.5", "scale0.25")


class FakeEngine(OCREngine):
    """Deterministic stand-in: returns the field's ground truth with a fixed confidence, or a
    configured raw string. Lets pipeline mechanics be tested without OCR binaries."""
    name = "fake"
    raw = None

    def recognize(self, crop_bgr, kind):
        return (self.raw if self.raw is not None else {"amount": "1,234", "rank": "Q", "name": "Cedar"}[kind]), 0.9


class FakeB(FakeEngine):
    name = "fake-b"


@pytest.fixture
def fakes(monkeypatch):
    monkeypatch.setitem(ENGINES, "fake", FakeEngine)
    monkeypatch.setitem(ENGINES, "fake-b", FakeB)


def _subset():
    return [(ax, c) for ax, c in D.all_conditions() if c.name in SUBSET]


def _golden_env_matches(name, engine):
    env = json.loads((RUNS / name / "summary.json").read_text())["env"]
    e = get_engine(engine)
    if not e.available()[0]:
        return False
    return env["opencv"] == cv2.__version__ and env["numpy"] == np.__version__ and env["engine_version"] == e.version()


@pytest.mark.ocr
@pytest.mark.parametrize("name,engine", [("dev_tesseract_basic", "tesseract+wl"), ("dev_rapidocrrec_basic", "rapidocr-rec")])
def test_v1_reproduces_v0_predictions(tmp_path, name, engine):
    if not _golden_env_matches(name, engine):
        pytest.skip("not the environment that produced the goldens")
    gold = {(r["cond"], r["fid"], r["field"]): (r["pred"], r["conf"], r["stage"])
            for r in store._read_jsonl(RUNS / name / "fields.jsonl")}
    run = P.run(S.simulated([0, 5], _subset()), P.PipelineConfig(engine=engine, grammar="v0"), tmp_path / "r")
    rows = [p for p in run.preds if p["mode"] == "pipeline"]
    assert len(rows) == 10 * 18
    for p in rows:
        assert (p["pred"], round(p["conf"], 4), p["stage"]) == gold[(p["condition"], p["fixture_id"], p["field"])]


def test_geometry_oracle_is_the_true_homography():
    fx = F.render(3)
    for cond in (D.Degradation(), D.Degradation(tilt_deg=40)):
        frame, H = D.apply_with_geometry(fx, cond, seed=7)
        assert (frame == D.apply(fx, cond, seed=7)).all()
        H_img2canon = np.linalg.inv(H)
        canon = C.warp_to_canonical(frame, H_img2canon)
        inner = (slice(200, 700), slice(200, 1400))
        assert np.abs(canon[inner].astype(float) - fx[inner].astype(float)).mean() < 12
        cal = C.calibrate(frame)
        assert corner_error_canon_px(cal.H, H_img2canon)["max"] < 2.0
        assert corner_error_canon_px(H_img2canon, H_img2canon)["max"] < 1e-6


def test_simulated_samples_match_v0_seeding():
    smp = S.simulated([4], _subset())
    names = [c.name for _, c in D.all_conditions()]
    for s in smp:
        assert s.meta["seed"] == 4 * 131 + names.index(s.condition)
        img, H = s.loader()
        assert (img == D.apply(F.render(4), D.Degradation(**s.meta["degradation"]), seed=s.meta["seed"])).all()


def test_modes_reference_cache_and_routing(tmp_path, fakes):
    cfg = P.PipelineConfig(engine="fake", route=(("rank", "fake-b"),),
                           modes=("pipeline", "oracle_geometry", "reference"))
    run = P.run(S.simulated([0, 1], _subset()[:2]), cfg, tmp_path / "r")
    assert run.modes() == ["pipeline", "oracle_geometry", "reference"]
    assert {p["engine"] for p in run.preds if p["kind"] == "rank"} == {"fake-b"}
    assert {p["engine"] for p in run.preds if p["kind"] != "rank"} == {"fake"}
    ref = [p for p in run.preds if p["mode"] == "reference"]
    assert len(ref) == 4 * 18 and sum(p["cached"] for p in ref) == 2 * 18   # 2 fixtures x 2 conditions
    for p in ref:
        assert p["mode"] == "reference" and p["frame_id"].endswith(str(p["fixture_id"]))
    pipe_frames = [f for f in run.frames if f["mode"] == "pipeline"]
    assert all(f["localize"]["corner_err_canon_px"]["max"] < 2.0 for f in pipe_frames)
    assert set(run.manifest["engines"]) == {"fake", "fake-b"}
    s = M.run_summary(run, n_boot=200)
    assert set(s["error_budget"]["losses"]) == {"camera", "localization_identification"}


def test_error_budget_arithmetic(tmp_path, fakes):
    run = P.run(S.simulated([0], _subset()[:1]), P.PipelineConfig(engine="fake", modes=("pipeline", "reference")),
                tmp_path / "r")
    b = M.error_budget(run, n_boot=100)
    exp = {m: np.mean([p["pred"] == p["gt"] for p in run.preds if p["mode"] == m]) for m in ("pipeline", "reference")}
    assert b["losses"]["camera_plus_localization"]["exact_match"]["diff"] == pytest.approx(exp["reference"] - exp["pipeline"])


def test_grammar_validity_and_shared_decode():
    g = G.get("fixture-v1")
    assert g.decode("amount", "1.234") == ("1,234", True)
    assert g.decode("amount", "12,34") == ("12,34", False)
    assert g.decode("rank", "io") == ("10", True) and g.decode("rank", "B") == ("B", False)
    assert g.decode("name", "") == ("", False)
    assert G.get("v0").decode("amount", "1.234") == ("1,234", None)
    with pytest.raises(ValueError):
        G.get("nope")


def test_redecode_needs_no_inference(tmp_path, fakes, monkeypatch):
    monkeypatch.setattr(FakeEngine, "raw", "12.34")
    run = P.run(S.simulated([0], _subset()[:1]), P.PipelineConfig(engine="fake", grammar="v0"), tmp_path / "r")
    assert {p["valid"] for p in run.preds if p["stage"] == "ok"} == {None}
    out = store.redecode(run, "fixture-v1", tmp_path / "r2")
    r2 = store.load_run(out)
    amounts = [p for p in r2.preds if p["kind"] == "amount" and p["stage"] == "ok"]
    assert all(p["pred"] == "12,34" and p["valid"] is False for p in amounts)
    assert r2.manifest["derived_from"]["op"] == "redecode:fixture-v1"


def test_physical_samples_identify_and_report_unidentified(tmp_path, fakes):
    from ocrbench import dataset as DS
    from test_dataset import BASE
    src = tmp_path / "src" / "dist-40_yaw-15"
    src.mkdir(parents=True)
    cv2.imwrite(str(src / "a.png"), D.apply(F.render(1003), D.Degradation(tilt_deg=15), seed=1))
    cv2.imwrite(str(src / "b.png"), D.apply(F.render(2, "ladder"), D.Degradation(), seed=2))
    cv2.imwrite(str(src / "c.png"), np.full((600, 800, 3), 90, np.uint8))   # no fixture visible
    root = tmp_path / "ds"
    DS.ingest(tmp_path / "src", root / "physical", {**BASE, "session_id": "p1"})
    DS.assign_split(root, "p1", "val")
    run = P.run(S.physical(root / "physical" / "p1", root), P.PipelineConfig(engine="fake", modes=("pipeline", "reference")),
                tmp_path / "r")
    assert run.source == "physical-controlled-fixture"
    pipe = {f["frame_id"]: f for f in run.frames if f["mode"] == "pipeline"}
    assert pipe["dist-40_yaw-15/a.png"]["fixture_id"] == 1003 and pipe["dist-40_yaw-15/a.png"]["family"] == "table"
    assert pipe["dist-40_yaw-15/b.png"]["family"] == "ladder" and pipe["dist-40_yaw-15/b.png"]["fixture_id"] == 2
    assert pipe["dist-40_yaw-15/c.png"]["stage"] == "localize_fail"
    s = M.summarize(*[x for x in (run.select("pipeline")[0],)], M.score(run.select("pipeline")[1], M.Policy()))
    assert s["n_frames"] == 3 and s["n_frames_without_truth"] == 1 and s["localize_fail_rate"] == pytest.approx(1 / 3)
    ladder_rows = [p for p in run.preds if p["mode"] == "pipeline" and p["family"] == "ladder"]
    assert len(ladder_rows) == 20 and M.by_field_size(M.score(ladder_rows, M.Policy()))
