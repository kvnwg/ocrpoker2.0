"""Replay frozen physical-controlled-fixture predictions without OCR or video."""
from pathlib import Path

from ocrbench import metrics, store


def test_e038_combined_replay():
    # raw exact, accepted, accepted wrong, confident wrong, voted exact, voted wrong
    expected = [(316, 312, 15, 3, 60, 1), (304, 304, 16, 3, 58, 2),
                (326, 319, 11, 0, 62, 0), (329, 323, 9, 0, 62, 0)]
    root = Path(__file__).resolve().parents[1] / "results"
    for i, target in enumerate(expected):
        session = f"desk-dry-{i}"
        label = f"{session}_video-hlg-sdr_tesseract_rank-rank-template+lex"
        run = store.load_run(root / session / "runs" / label)
        assert run.source == "physical-controlled-fixture"
        frames, preds = run.select("pipeline")
        clusters = metrics.cluster_map(frames)
        assert len(set(clusters.values())) == 4
        rows = metrics.score(preds, metrics.Policy.from_manifest(run.manifest), clusters)
        summary = metrics.summarize(frames, rows)
        votes = metrics.vote_rows(rows)
        assert summary["n_fields"] == 370 and len(votes) == 74
        keys = ("exact_match", "coverage", "accepted_incorrect_rate", "confident_incorrect_rate")
        counts = tuple(round(summary[k] * 370) for k in keys)
        assert counts == target[:4], session
        assert sum(v["exact"] for v in votes) == target[4]
        assert sum(v["silent_wrong"] for v in votes) == target[5]
