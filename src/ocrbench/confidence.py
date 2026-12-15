"""Confidence calibration metrics, computed post hoc from fields.jsonl.

Motivation (secondhand prior, not reproduced here): a reported physical Apple Vision run had
mean confidence 0.95-0.96 on correct reads and 0.89-0.90 on incorrect ones, i.e. confidence alone
separated them poorly. These metrics make that measurable for every engine and session.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def auroc(scores: np.ndarray, labels: np.ndarray) -> float:
    """P(score_correct > score_incorrect), ties count half. nan if one class is absent."""
    pos, neg = scores[labels], scores[~labels]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    allv = np.concatenate([pos, neg])
    order = allv.argsort(kind="mergesort")
    ranks = np.empty(len(allv))
    sorted_v = allv[order]
    i = 0
    while i < len(sorted_v):  # average ranks over ties
        j = i
        while j + 1 < len(sorted_v) and sorted_v[j + 1] == sorted_v[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    r_pos = ranks[:len(pos)].sum()
    return float((r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def ece(scores: np.ndarray, labels: np.ndarray, bins: int = 10) -> float:
    if len(scores) == 0:
        return float("nan")
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(scores, edges) - 1, 0, bins - 1)
    total = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            total += m.mean() * abs(scores[m].mean() - labels[m].mean())
    return float(total)


def risk_coverage(scores: np.ndarray, labels: np.ndarray, thresholds=(0.0, 0.5, 0.7, 0.8, 0.9, 0.95)) -> list[dict]:
    out = []
    for t in thresholds:
        keep = scores >= t
        out.append({"thr": t, "coverage": float(keep.mean()) if len(scores) else float("nan"),
                    "accepted_accuracy": float(labels[keep].mean()) if keep.any() else float("nan")})
    return out


def confidence_metrics(fields: list[dict]) -> dict:
    """Over non-missing predictions with valid confidence only; coverage here is conditional."""
    rows = [r for r in fields if not r["missing"] and not r.get("invalid_confidence", False)]
    if not rows:
        return {"n_scored": 0}
    s = np.array([r["conf"] for r in rows], float)
    y = np.array([bool(r["exact"]) for r in rows])
    return {
        "n_scored": int(len(rows)),
        "conf_mean_correct": float(s[y].mean()) if y.any() else float("nan"),
        "conf_mean_incorrect": float(s[~y].mean()) if (~y).any() else float("nan"),
        "auroc_conf_vs_correct": auroc(s, y),
        "ece": ece(s, y),
        "risk_coverage": risk_coverage(s, y),
    }


def load_fields(run_dir: Path) -> list[dict]:
    p = Path(run_dir) / "fields.jsonl"
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
