"""M1 acceptance: metrics are pure functions of stored predictions.

The v0 golden summaries (overall and every condition) are reproduced exactly from the stored
per-field predictions alone, and the bootstrap intervals behave."""
import json
import math
from pathlib import Path

import numpy as np
import pytest

from ocrbench import metrics as M
from ocrbench import store

RUNS = Path(__file__).resolve().parents[1] / "results" / "runs"
GOLDENS = ["dev_tesseract_basic", "dev_rapidocrrec_basic"]
KEY_MAP = {"calib_fail_rate": "localize_fail_rate"}
APPROX = {"quality_mean", "geometry_mean"}


def _same(a, b, path="", approx=False):
    if isinstance(b, dict):
        assert isinstance(a, dict), path
        for k, v in b.items():
            ka = KEY_MAP.get(k, k)
            assert ka in a, f"{path}/{k} missing"
            _same(a[ka], v, f"{path}/{k}", approx or k in APPROX)
        return
    if isinstance(b, float) and math.isnan(b):
        assert isinstance(a, float) and math.isnan(a), path
        return
    if approx and isinstance(b, float):
        assert math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12), (path, a, b)
        return
    assert a == b, (path, a, b)


def _scored(name):
    run = store.load_run(RUNS / name)
    fr, pr = run.select("pipeline")
    cl = M.cluster_map(fr)
    return run, fr, pr, cl, M.score(pr, M.Policy.from_manifest(run.manifest), cl)


@pytest.mark.parametrize("name", GOLDENS)
def test_reproduces_golden_summary_exactly(name):
    legacy = json.loads((RUNS / name / "summary.json").read_text())
    run, fr, pr, cl, sr = _scored(name)
    assert run.schema == 0 and run.source == "simulated"
    _same(M.summarize(fr, sr), legacy["overall"], "overall")
    bc = M.by_condition(fr, sr)
    assert list(bc) == list(legacy["per_condition"])
    for cond, ref in legacy["per_condition"].items():
        _same(bc[cond], ref, cond)


@pytest.mark.parametrize("name", GOLDENS)
def test_recomputed_flags_match_v0(name):
    _, _, pr, _, sr = _scored(name)
    keys = ("edit", "exact", "missing", "rejected", "confident_wrong")
    assert all(tuple(s[k] for k in keys) == tuple(p["legacy"][k] for k in keys) for p, s in zip(pr, sr))


def test_policy_change_needs_no_inference():
    _, fr, pr, cl, _ = _scored(GOLDENS[0])
    strict = M.summarize(fr, M.score(pr, M.Policy(reject_thr=0.9), cl))
    loose = M.summarize(fr, M.score(pr, M.Policy(reject_thr=0.1), cl))
    assert strict["coverage"] < loose["coverage"] and strict["exact_match"] == loose["exact_match"]


def test_bootstrap_brackets_point_and_is_deterministic():
    _, fr, _, cl, sr = _scored(GOLDENS[0])
    s = M.summarize(fr, sr)
    a, b = M.bootstrap_ci(fr, sr, cl, n_boot=500), M.bootstrap_ci(fr, sr, cl, n_boot=500)
    assert a == b and a["n_clusters"] == 12
    for m in ("exact_match", "char_acc", "complete_record", "missing_rate"):
        lo, hi = a[m]
        assert lo <= s[m] <= hi and hi > lo


def _toy(n_clusters, rows_per, p, seed):
    rng = np.random.default_rng(seed)
    frames, srows, cl = [], [], {}
    for c in range(n_clusters):
        fid = f"f{c}"
        frames.append({"frame_id": fid, "stage": "ok"})
        cl[fid] = f"c{c}"
        acc = rng.random() * 0.2 + p - 0.1   # clusters differ, as fixtures do
        for _ in range(rows_per):
            ok = bool(rng.random() < acc)
            srows.append({"frame_id": fid, "cluster": f"c{c}", "scored": True, "exact": ok, "edit": 0 if ok else 1,
                          "gt_len": 5, "missing": False, "rejected": False, "accepted": True,
                          "confident_wrong": False})
    return frames, srows, cl


def test_ci_narrows_with_more_clusters():
    w = []
    for n in (10, 200):
        fr, sr, cl = _toy(n, 20, 0.8, 1)
        lo, hi = M.bootstrap_ci(fr, sr, cl, n_boot=400)["exact_match"]
        w.append(hi - lo)
    assert w[1] < w[0] / 2


def test_paired_diff_on_known_shift():
    fr, sa, cl = _toy(40, 20, 0.9, 2)
    sb = [{**r, "exact": r["exact"] and (i % 2 == 0)} for i, r in enumerate(sa)]
    d = M.paired_diff(fr, sa, fr, sb, cl, "exact_match", n_boot=400)
    a = np.mean([r["exact"] for r in sa])
    b = np.mean([r["exact"] for r in sb])
    assert math.isclose(d["diff"], a - b) and d["ci"][0] <= d["diff"] <= d["ci"][1] and d["ci"][0] > 0


def test_v1_roundtrip(tmp_path):
    frames = [{"frame_id": "c/1", "mode": "pipeline", "fixture_id": 1, "family": "table", "condition": "c",
               "axis": "x", "stage": "ok", "ms": {"frame": 5.0}}]
    preds = [{"frame_id": "c/1", "mode": "pipeline", "field": "pot", "kind": "amount", "group": "pot", "gt": "1,200",
              "legible": True, "raw": "1.200", "pred": "1,200", "valid": True, "conf": 0.91, "stage": "ok",
              "condition": "c", "ms": {"enhance": 1.0, "recognize": 2.0}}]
    store.write_run(tmp_path / "r", {"source": "simulated", "label": "t"}, frames, preds)
    run = store.load_run(tmp_path / "r")
    assert run.schema == 1 and run.frames == frames and run.preds == preds
    s = M.summarize(*run.select("pipeline")[:1], M.score(run.preds, M.Policy()))
    assert s["exact_match"] == 1.0 and s["crop_ms"]["p50"] == 3.0
    with pytest.raises(ValueError):
        store.write_run(tmp_path / "bad", {"source": "made-up"}, frames, preds)


def test_unidentified_frames_are_counted_not_dropped():
    frames = [{"frame_id": "a", "stage": "ok"}, {"frame_id": "b", "stage": "localize_fail"}]
    srows = M.score([{"frame_id": "a", "field": "pot", "kind": "amount", "gt": "5", "pred": "5", "conf": 0.9}],
                    M.Policy())
    s = M.summarize(frames, srows)
    assert s["n_frames"] == 2 and s["n_frames_without_truth"] == 1
    assert s["exact_match"] == 1.0 and s["complete_record"] == 0.5 and s["localize_fail_rate"] == 0.5


def test_smallest_reliable_size_requires_all_larger_sizes():
    sizes = {8: {"exact": 0.5}, 10: {"exact": 0.96}, 12: {"exact": 0.9}, 14: {"exact": 1.0}, 17: {"exact": 1.0}}
    assert M.smallest_reliable_size(sizes) == 14
    assert M.smallest_reliable_size({8: {"exact": 0.2}}) is None
    assert M.smallest_reliable_size({8: {"exact": 1.0}, 10: {"exact": 1.0}}) == 8


def test_camera_limit_size_ignores_recognizer_errors_shared_with_reference():
    ref = {8: {"exact": 1.0}, 12: {"exact": 1.0}, 20: {"exact": 0.8}, 42: {"exact": 0.8}}
    pipe = {8: {"exact": 0.3}, 12: {"exact": 0.95}, 20: {"exact": 0.75}, 42: {"exact": 0.8}}
    assert M.smallest_reliable_size(pipe) is None
    assert M.smallest_camera_ok_size(pipe, ref) == 12
