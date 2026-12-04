"""metrics.paired_runs: pairing by fixture, condition filter, difference sign."""
from ocrbench.metrics import paired_runs
from ocrbench.report import render_paired
from ocrbench.store import Run


def _run(label, cond, cards, correct):
    frames, preds = [], []
    for fid, n_frames in cards.items():
        for j in range(n_frames):
            fr = f"{cond}/{fid}/{j}"
            frames.append({"frame_id": fr, "mode": "pipeline", "fixture_id": fid, "family": "table",
                           "condition": cond, "stage": "ok", "ms": {}})
            for k in range(4):
                gt = f"v{k}"
                preds.append({"frame_id": fr, "mode": "pipeline", "fixture_id": fid, "family": "table",
                              "condition": cond, "field": f"f{k}", "kind": "amount", "gt": gt,
                              "pred": gt if k < correct[fid] else "x", "conf": 0.9})
    return Run(None, {"label": label, "source": "physical-controlled-fixture", "policy": {}}, frames, preds)


def test_paired_runs_uses_common_fixtures_and_condition():
    a = _run("video", "video", {0: 5, 1: 5, 2: 5}, {0: 4, 1: 3, 2: 2})
    b = _run("photo", "blockA", {0: 1, 1: 1, 3: 1}, {0: 4, 1: 4, 3: 0})
    b.frames += [{**f, "frame_id": "other/" + f["frame_id"], "condition": "other"} for f in b.frames]
    res = paired_runs(a, b, "video", "blockA", n_boot=200)
    t = res["table"]
    assert t["n_fixtures"] == 2 and t["fixtures"] == ["table:0", "table:1"]
    assert t["a"]["exact_match"] == 7 / 8 and t["b"]["exact_match"] == 1.0
    assert abs(t["diff"]["exact_match"]["diff"] - (-1 / 8)) < 1e-12
    assert t["per_fixture"]["table:1"] == {"a_frames": 5, "a_k": 15, "a_n": 20, "b_frames": 1, "b_k": 4, "b_n": 4}
    assert "Table cards (2 fixtures)" in render_paired(res, "video", "photo")
