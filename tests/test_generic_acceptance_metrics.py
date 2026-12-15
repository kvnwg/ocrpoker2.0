"""Generic transcription metrics: synthetic text only, no application footage."""
import math

import pytest

from ocrbench.confidence import confidence_metrics
from ocrbench.metrics import Policy, bootstrap_ci, cluster_map, score, summarize


def _example(i, pred, conf, gt="LABEL"):
    return {"frame_id": f"f{i}", "field": "label", "kind": "text", "pred": pred,
            "gt": gt, "conf": conf}


@pytest.mark.parametrize("confidence", [None, float("nan"), float("inf"), -float("inf"),
                                       -0.01, 1.01, "invalid", True, False, [], {}])
def test_invalid_confidence_abstains_even_at_zero_threshold(confidence):
    row = score([_example(0, "WRONG", confidence)], Policy(reject_thr=0))[0]
    assert row["invalid_confidence"]
    assert row["rejected"] and not row["accepted"]
    assert not row["confident_wrong"]
    assert math.isfinite(row["conf"])


def test_raw_correct_and_accepted_wrong_are_distinct():
    preds = [
        _example(0, "LABEL", 0.9),  # accepted correct
        _example(1, "WRONG", 0.6),  # accepted wrong, below high-confidence cutoff
        _example(2, "LABEL", 0.1),  # correct but rejected
        _example(3, "WRONG", 0.95), # accepted wrong, high confidence
        _example(4, "", 0.0),      # missing
    ]
    frames = [{"frame_id": p["frame_id"], "stage": "ok"} for p in preds]
    clusters = cluster_map(frames)
    rows = score(preds, Policy(), clusters)
    s = summarize(frames, rows)
    assert s["exact_match"] == pytest.approx(2 / 5)
    assert s["coverage"] == pytest.approx(3 / 5)
    assert s["accepted_exact"] == pytest.approx(1 / 3)
    assert s["accepted_incorrect_rate"] == pytest.approx(2 / 5)
    assert s["correct_output_coverage"] == pytest.approx(1 / 5)
    assert s["confident_incorrect_rate"] == pytest.approx(1 / 5)
    assert s["coverage"] == pytest.approx(
        s["correct_output_coverage"] + s["accepted_incorrect_rate"]
    )
    ci = bootstrap_ci(frames, rows, clusters, n_boot=200)
    for key in ("accepted_incorrect_rate", "correct_output_coverage"):
        lo, hi = ci[key]
        assert 0 <= lo <= s[key] <= hi <= 1


def test_calibration_excludes_invalid_confidences():
    rows = score([_example(0, "LABEL", 0.9),
                  _example(1, "WRONG", float("nan"))], Policy())
    assert confidence_metrics(rows)["n_scored"] == 1


@pytest.mark.parametrize("key", ["reject_thr", "conf_thr"])
@pytest.mark.parametrize("value", [math.nan, math.inf, -0.1, 1.1, True])
def test_policy_rejects_invalid_thresholds(key, value):
    with pytest.raises(ValueError, match=key):
        Policy(**{key: value})


def test_unknown_and_illegible_truth_excluded_from_denominator():
    preds = [_example(0, "LABEL", .5), _example(1, "bad", .9, None),
             dict(_example(2, "bad", .9), legible=False)]
    frames = [{"frame_id": p["frame_id"], "stage": "ok"} for p in preds]
    s = summarize(frames, score(preds, Policy()))
    assert s["n_fields"] == 1
    assert s["correct_output_coverage"] == 1
    assert s["accepted_incorrect_rate"] == 0


@pytest.mark.parametrize("name", ["manifest.json", "frames.jsonl", "predictions.jsonl",
                                  "fields.jsonl", "summary.json"])
def test_existing_run_untouched(tmp_path, name):
    from ocrbench.store import write_run
    path = tmp_path / name
    path.write_bytes(b"original")
    with pytest.raises(FileExistsError):
        write_run(tmp_path, {"source": "simulated"}, [], [])
    assert list(tmp_path.iterdir()) == [path]
    assert path.read_bytes() == b"original"


def test_vote_requires_stable_truth():
    from ocrbench.metrics import vote_rows
    rows = score([_example(0, "A", .9, "A"), _example(1, "A", .9, "B")],
                 Policy(), {"f0": "shared", "f1": "shared"})
    with pytest.raises(ValueError, match="conflicting"):
        vote_rows(rows)
