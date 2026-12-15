"""Pure metrics over stored predictions (ADR-001 M1). Nothing here runs inference.

Definitions (identical to the v0 harness wherever v0 defined them):
  scored field      ground truth known and legible
  missing           decoded prediction empty; includes fields of frames that failed localization
                    or identification when their ground truth is known
  rejected          missing, invalid confidence, confidence < reject_thr, or (reject_invalid and grammar-invalid)
  accepted          not rejected; coverage = share of scored fields accepted
  accepted wrong    accepted and wrong, regardless of the high-confidence threshold
  correct coverage  accepted and exact as a share of all scored fields
  confident wrong   accepted, wrong, and confidence >= conf_thr (a subset of accepted wrong)
  char_acc          1 - total edit distance / total ground-truth characters (floored at 0)
  complete record   every scored field of the frame exact; frames that failed before
                    recognition count as failures
Frames whose ground truth is unknown (physical frames that could not be identified) contribute no
field rows; they are counted in the frame-level rates and never silently dropped.

Uncertainty: percentile bootstrap that resamples clusters (by default the fixture, since a
fixture's text is shared by every frame that shows it). Paired differences reuse the same
resamples for both arms.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from .confidence import confidence_metrics
from .ocr.base import levenshtein
from .store import Run

BOOT_SEED = 20261203
N_BOOT = 2000
CI_METRICS = ("exact_match", "char_acc", "complete_record", "missing_rate", "rejection_rate", "coverage",
              "accepted_exact", "confident_incorrect_rate", "accepted_incorrect_rate", "correct_output_coverage")
_STATS = ("rows", "exact", "edit", "gt_len", "missing", "rejected", "accepted", "acc_exact", "conf_wrong",
          "frames", "record_ok")
_K = {name: i for i, name in enumerate(_STATS)}


@dataclass(frozen=True)
class Policy:
    reject_thr: float = 0.5
    conf_thr: float = 0.8
    reject_invalid: bool = False
    conf_key: str = "conf"

    def __post_init__(self):
        for name in ("reject_thr", "conf_thr"):
            value = getattr(self, name)
            if isinstance(value, (bool, np.bool_)) or not 0 <= value <= 1:
                raise ValueError(f"{name} must be a probability in [0, 1]")

    @classmethod
    def from_manifest(cls, manifest: dict, **overrides) -> "Policy":
        base = {k: v for k, v in (manifest.get("policy") or {}).items() if k in cls.__dataclass_fields__}
        return cls(**{**base, **overrides})


def cluster_map(frames: list, by: str = "fixture") -> dict:
    """frame_id -> cluster key. 'fixture' groups every frame showing the same fixture."""
    out = {}
    for f in frames:
        if by == "fixture" and f.get("fixture_id") is not None:
            out[f["frame_id"]] = f"{f.get('family') or 'table'}:{f['fixture_id']}"
        elif by == "session" and f.get("session_id"):
            out[f["frame_id"]] = f"session:{f['session_id']}"
        else:
            out[f["frame_id"]] = f"frame:{f['frame_id']}"
    return out


def score(preds: list, policy: Policy, clusters: dict | None = None) -> list:
    out = []
    clusters = clusters or {}
    for r in preds:
        gt = r.get("gt")
        scored = gt is not None and bool(r.get("legible", True))
        pred = r.get("pred") or ""
        c = r.get(policy.conf_key)
        try:
            conf = float("nan") if isinstance(c, (bool, np.bool_)) else float(c)
        except (TypeError, ValueError, OverflowError):
            conf = float("nan")
        invalid_confidence = not (np.isfinite(conf) and 0.0 <= conf <= 1.0)
        if invalid_confidence:
            conf = 0.0
        missing = pred == ""
        rejected = missing or invalid_confidence or conf < policy.reject_thr or (policy.reject_invalid and r.get("valid") is False)
        exact = scored and pred == gt
        ms = r.get("ms") or {}
        crop_ms = None
        if not r.get("cached") and ms.get("recognize") is not None:
            crop_ms = ms["recognize"] + (ms.get("enhance") or 0.0)
        out.append({
            "frame_id": r["frame_id"], "mode": r.get("mode", "pipeline"), "field": r["field"], "kind": r["kind"],
            "group": r.get("group", r["field"]), "condition": r.get("condition"), "axis": r.get("axis"),
            "stage": r.get("stage", "ok"), "engine": r.get("engine"),
            "cluster": clusters.get(r["frame_id"], f"frame:{r['frame_id']}"),
            "scored": scored, "gt": gt, "pred": pred, "gt_len": len(gt) if scored else 0,
            "edit": levenshtein(pred, gt) if scored else 0, "exact": exact, "missing": missing,
            "rejected": rejected, "accepted": not rejected,
            "confident_wrong": (not rejected) and scored and (not exact) and conf >= policy.conf_thr,
            "conf": conf, "invalid_confidence": bool(invalid_confidence), "valid": r.get("valid"), "crop_ms": crop_ms,
        })
    return out


def _mean(xs) -> float:
    return float(np.mean(xs)) if len(xs) else float("nan")


def _pct(v, q) -> float:
    return float(np.percentile(v, q)) if len(v) else float("nan")


def record_ok(frames: list, srows: list) -> dict:
    by_frame: dict = {}
    for r in srows:
        if r["scored"]:
            by_frame.setdefault(r["frame_id"], []).append(r["exact"])
    return {f["frame_id"]: bool(f.get("stage") == "ok" and by_frame.get(f["frame_id"])
                                and all(by_frame[f["frame_id"]])) for f in frames}


def summarize(frames: list, srows: list) -> dict:
    if not frames:
        return {}
    rows = [r for r in srows if r["scored"]]
    rec = record_ok(frames, srows)
    with_truth = {r["frame_id"] for r in rows}
    gt_len = sum(r["gt_len"] for r in rows)
    edit = sum(r["edit"] for r in rows)
    acc = [r for r in rows if r["accepted"]]
    crop = [r["crop_ms"] for r in rows if r["stage"] in ("ok", "ocr_error") and r["crop_ms"] is not None]
    fms = [f["ms"]["frame"] for f in frames if (f.get("ms") or {}).get("frame") is not None]
    by_kind = {}
    for kind in sorted({r["kind"] for r in rows}):
        sub = [r for r in rows if r["kind"] == kind]
        by_kind[kind] = {
            "n": len(sub),
            "char_acc": max(0.0, 1 - sum(r["edit"] for r in sub) / max(1, sum(r["gt_len"] for r in sub))),
            "exact": _mean([r["exact"] for r in sub]),
        }
    groups: dict = {}
    for r in rows:
        groups.setdefault((r["frame_id"], r["group"]), []).append(r["exact"])
    rejection = _mean([r["rejected"] for r in rows])
    return {
        "n_frames": len(frames),
        "n_fields": len(rows),
        "n_frames_without_truth": sum(1 for f in frames if f["frame_id"] not in with_truth),
        "char_acc": max(0.0, 1 - edit / max(1, gt_len)),
        "cer": edit / max(1, gt_len),
        "exact_match": _mean([r["exact"] for r in rows]),
        "complete_record": _mean([rec[f["frame_id"]] for f in frames]),
        "group_record": _mean([all(v) for v in groups.values()]),
        "missing_rate": _mean([r["missing"] for r in rows]),
        "rejection_rate": rejection,
        "coverage": 1.0 - rejection,
        "accepted_exact": _mean([r["exact"] for r in acc]),
        "accepted_incorrect_rate": _mean([r["accepted"] and not r["exact"] for r in rows]),
        "correct_output_coverage": _mean([r["accepted"] and r["exact"] for r in rows]),
        "confident_incorrect_rate": _mean([r["confident_wrong"] for r in rows]),
        "localize_fail_rate": _mean([f.get("stage") == "localize_fail" for f in frames]),
        "id_fail_rate": _mean([f.get("stage") == "id_fail" for f in frames]),
        "ocr_error_rate": _mean([r["stage"] == "ocr_error" for r in rows]),
        "crop_ms": {"p50": _pct(crop, 50), "p95": _pct(crop, 95), "p99": _pct(crop, 99)},
        "frame_ms": {"p50": _pct(fms, 50), "p95": _pct(fms, 95), "p99": _pct(fms, 99)},
        "by_kind": by_kind,
    }


# ---------------- uncertainty ----------------

def _stats_matrix(frames: list, srows: list, clusters: dict, keys: list | None = None):
    rec = record_ok(frames, srows)
    names = keys if keys is not None else sorted({clusters.get(f["frame_id"], f"frame:{f['frame_id']}") for f in frames})
    idx = {c: i for i, c in enumerate(names)}
    S = np.zeros((len(names), len(_STATS)))
    for r in srows:
        i = idx.get(r["cluster"])
        if i is None or not r["scored"]:
            continue
        S[i, _K["rows"]] += 1
        S[i, _K["exact"]] += r["exact"]
        S[i, _K["edit"]] += r["edit"]
        S[i, _K["gt_len"]] += r["gt_len"]
        S[i, _K["missing"]] += r["missing"]
        S[i, _K["rejected"]] += r["rejected"]
        S[i, _K["accepted"]] += r["accepted"]
        S[i, _K["acc_exact"]] += r["accepted"] and r["exact"]
        S[i, _K["conf_wrong"]] += r["confident_wrong"]
    for f in frames:
        i = idx.get(clusters.get(f["frame_id"], f"frame:{f['frame_id']}"))
        if i is None:
            continue
        S[i, _K["frames"]] += 1
        S[i, _K["record_ok"]] += rec[f["frame_id"]]
    return names, S


def _from_totals(T: np.ndarray) -> dict:
    t = {k: T[..., i] for k, i in _K.items()}
    with np.errstate(invalid="ignore", divide="ignore"):
        rej = t["rejected"] / t["rows"]
        return {
            "exact_match": t["exact"] / t["rows"],
            "char_acc": np.maximum(0.0, 1 - t["edit"] / np.maximum(1, t["gt_len"])),
            "complete_record": t["record_ok"] / t["frames"],
            "missing_rate": t["missing"] / t["rows"],
            "rejection_rate": rej,
            "coverage": 1 - rej,
            "accepted_exact": t["acc_exact"] / t["accepted"],
            "accepted_incorrect_rate": (t["accepted"] - t["acc_exact"]) / t["rows"],
            "correct_output_coverage": t["acc_exact"] / t["rows"],
            "confident_incorrect_rate": t["conf_wrong"] / t["rows"],
        }


def _weights(n: int, n_boot: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.multinomial(n, np.full(n, 1.0 / n), size=n_boot).astype(float)


def bootstrap_ci(frames: list, srows: list, clusters: dict, n_boot: int = N_BOOT, seed: int = BOOT_SEED,
                 level: float = 0.95) -> dict:
    names, S = _stats_matrix(frames, srows, clusters)
    out: dict = {"n_clusters": len(names), "level": level, "n_boot": n_boot}
    if len(names) < 2:
        return {**out, **{m: [float("nan"), float("nan")] for m in CI_METRICS}}
    boot = _from_totals(_weights(len(names), n_boot, seed) @ S)
    lo, hi = 50 * (1 - level), 50 * (1 + level)
    for m in CI_METRICS:
        v = boot[m]
        out[m] = [float(np.nanpercentile(v, lo)), float(np.nanpercentile(v, hi))] if np.isfinite(v).any() \
            else [float("nan"), float("nan")]
    return out


def paired_diff(frames_a: list, srows_a: list, frames_b: list, srows_b: list, clusters: dict,
                metric: str = "exact_match", n_boot: int = N_BOOT, seed: int = BOOT_SEED, level: float = 0.95) -> dict:
    """metric(a) - metric(b) over clusters present in both, with a paired cluster bootstrap."""
    ca = {clusters.get(f["frame_id"]) for f in frames_a}
    cb = {clusters.get(f["frame_id"]) for f in frames_b}
    names = sorted(c for c in ca & cb if c is not None)
    if not names:
        return {"diff": float("nan"), "ci": [float("nan"), float("nan")], "n_clusters": 0}
    _, A = _stats_matrix(frames_a, srows_a, clusters, names)
    _, B = _stats_matrix(frames_b, srows_b, clusters, names)
    point = float(_from_totals(A.sum(0))[metric] - _from_totals(B.sum(0))[metric])
    if len(names) < 2:
        return {"diff": point, "ci": [float("nan"), float("nan")], "n_clusters": len(names)}
    W = _weights(len(names), n_boot, seed)
    d = _from_totals(W @ A)[metric] - _from_totals(W @ B)[metric]
    lo, hi = 50 * (1 - level), 50 * (1 + level)
    return {"diff": point, "ci": [float(np.nanpercentile(d, lo)), float(np.nanpercentile(d, hi))],
            "n_clusters": len(names)}


# ---------------- slices ----------------

def by_condition(frames: list, srows: list, clusters: dict | None = None, n_boot: int = N_BOOT,
                 seed: int = BOOT_SEED) -> dict:
    order: list = []
    for f in frames:
        if f.get("condition") not in order:
            order.append(f.get("condition"))
    rows_by: dict = {}
    for r in srows:
        rows_by.setdefault(r["condition"], []).append(r)
    out = {}
    for cond in order:
        fr = [f for f in frames if f.get("condition") == cond]
        sr = rows_by.get(cond, [])
        s = summarize(fr, sr)
        s["axis"] = fr[0].get("axis")
        q = [f["quality"] for f in fr if f.get("quality")]
        if q:
            s["quality_mean"] = {k: float(np.nanmean([x[k] for x in q if k in x])) for k in q[0]}
        g = [f["localize"]["geometry"] for f in fr if (f.get("localize") or {}).get("geometry")]
        if g:
            s["geometry_mean"] = {k: float(np.mean([x[k] for x in g])) for k in g[0]}
        sizes = by_field_size(sr)
        if sizes:
            s["by_text_size"] = sizes
            s["smallest_reliable_size"] = smallest_reliable_size(sizes)
        if clusters is not None:
            s["ci"] = bootstrap_ci(fr, sr, clusters, n_boot, seed)
        out[cond] = s
    return out


def by_field_size(srows: list) -> dict:
    """Exact match per ladder text size (fields named like 'L17_amount')."""
    from .layout import ladder_size
    out: dict = {}
    for r in srows:
        size = ladder_size(r["field"]) if r["scored"] else None
        if size is None:
            continue
        d = out.setdefault(size, {"n": 0, "exact": 0, "missing": 0})
        d["n"] += 1
        d["exact"] += r["exact"]
        d["missing"] += r["missing"]
    return {s: {"n": d["n"], "k": d["exact"], "exact": d["exact"] / d["n"], "missing": d["missing"] / d["n"]}
            for s, d in sorted(out.items())}


def smallest_reliable_size(sizes: dict, thr: float = 0.95) -> int | None:
    """Smallest ladder size that is read with exact match >= thr, with every larger size also >= thr."""
    best = None
    for size in sorted(sizes, reverse=True):
        if sizes[size]["exact"] >= thr:
            best = size
        else:
            break
    return best


def smallest_camera_ok_size(pipe_sizes: dict, ref_sizes: dict, tol: float = 0.10) -> int | None:
    """Smallest ladder size where the full pipeline stays within `tol` of the digital reference at
    that size and every larger size: below it, the camera (not the recognizer) is the limit."""
    best = None
    for size in sorted(pipe_sizes, reverse=True):
        if size not in ref_sizes:
            break
        if pipe_sizes[size]["exact"] >= ref_sizes[size]["exact"] - tol:
            best = size
        else:
            break
    return best


# ---------------- error budget ----------------

BUDGET_PAIRS = (("camera", "reference", "oracle_geometry"),
                ("localization_identification", "oracle_geometry", "pipeline"),
                ("camera_plus_localization", "reference", "pipeline"))


def _mode_rows(run: Run, mode: str, policy: Policy, cluster_by: str):
    fr, pr = run.select(mode)
    cl = cluster_map(fr, cluster_by)
    return fr, score(pr, policy, cl), cl


def _budget_data(run: Run, policy: Policy, cluster_by: str) -> dict:
    present = [m for m in ("reference", "oracle_geometry", "pipeline") if m in run.modes()]
    return {m: _mode_rows(run, m, policy, cluster_by) for m in present}


def error_budget(run: Run, policy: Policy | None = None, cluster_by: str = "fixture", n_boot: int = N_BOOT,
                 seed: int = BOOT_SEED, condition: str | None = None, _data: dict | None = None) -> dict:
    """Where accuracy is lost: digital reference -> camera with true geometry -> full pipeline.
    Each loss is a paired difference with a cluster-bootstrap interval."""
    policy = policy or Policy.from_manifest(run.manifest)
    data = _data if _data is not None else _budget_data(run, policy, cluster_by)
    if len(data) < 2:
        return {}
    if condition is not None:
        data = {m: ([f for f in fr if f.get("condition") == condition],
                    [r for r in sr if r["condition"] == condition], cl) for m, (fr, sr, cl) in data.items()}
    clusters: dict = {}
    for _, _, cl in data.values():
        clusters.update(cl)
    out: dict = {"modes": {}, "losses": {}}
    for m, (fr, sr, _) in data.items():
        s = summarize(fr, sr)
        out["modes"][m] = {"exact_match": s.get("exact_match"), "complete_record": s.get("complete_record"),
                           "ci": bootstrap_ci(fr, sr, clusters, n_boot, seed)}
    for name, a, b in BUDGET_PAIRS:
        if a in data and b in data:
            if name == "camera_plus_localization" and "oracle_geometry" in data:
                continue
            fa, sa, _ = data[a]
            fb, sb, _ = data[b]
            out["losses"][name] = {m: paired_diff(fa, sa, fb, sb, clusters, m, n_boot, seed)
                                   for m in ("exact_match", "complete_record")}
    return out


# ---------------- whole-run summary ----------------

def run_summary(run: Run, policy: Policy | None = None, cluster_by: str = "fixture", n_boot: int = N_BOOT,
                seed: int = BOOT_SEED, per_condition_budget: bool = True) -> dict:
    policy = policy or Policy.from_manifest(run.manifest)
    out = {"label": run.label, "source": run.source, "schema_version": run.schema, "policy": asdict(policy),
           "cluster_by": cluster_by, "pipeline": run.manifest.get("pipeline"), "engines": run.manifest.get("engines"),
           "env": run.manifest.get("env"), "resources": run.manifest.get("resources"),
           "samples": run.manifest.get("samples"), "disclaimer": run.manifest.get("disclaimer"), "modes": {}}
    for m in run.modes():
        fr, sr, cl = _mode_rows(run, m, policy, cluster_by)
        entry = {"overall": summarize(fr, sr), "ci": bootstrap_ci(fr, sr, cl, n_boot, seed),
                 "by_condition": by_condition(fr, sr, cl, n_boot, seed),
                 "confidence": confidence_metrics([r for r in sr if r["scored"]])}
        sizes = by_field_size(sr)
        if sizes:
            entry["by_text_size"] = sizes
        out["modes"][m] = entry
    ref = out["modes"].get("reference", {}).get("by_condition", {})
    for mode in ("pipeline", "oracle_geometry"):
        for cond, c in out["modes"].get(mode, {}).get("by_condition", {}).items():
            if c.get("by_text_size") and (ref.get(cond) or {}).get("by_text_size"):
                c["smallest_camera_ok_size"] = smallest_camera_ok_size(c["by_text_size"], ref[cond]["by_text_size"])
    data = _budget_data(run, policy, cluster_by)
    budget = error_budget(run, policy, cluster_by, n_boot, seed, _data=data)
    if budget:
        out["error_budget"] = budget
        if per_condition_budget:
            conds = [c for c in out["modes"][run.modes()[0]]["by_condition"]]
            out["error_budget_by_condition"] = {c: error_budget(run, policy, cluster_by, n_boot, seed, condition=c,
                                                                _data=data) for c in conds}
    return out


# ---------------- paired comparison of two runs (e.g. video frames vs photos) ----------------

PAIRED_METRICS = ("exact_match", "char_acc", "complete_record", "missing_rate")


def paired_runs(run_a: Run, run_b: Run, cond_a: str | None = None, cond_b: str | None = None,
                mode: str = "pipeline", policy: Policy | None = None, n_boot: int = N_BOOT,
                seed: int = BOOT_SEED) -> dict:
    """Arm a vs arm b, paired by fixture: only fixtures present in both arms are used, each arm is
    summarised over those fixtures with a cluster bootstrap, and a - b uses the same resamples for both
    arms. Fixtures differ in their text, so pairing removes the between-card variation.
    Also split by family (table, ladder), with per-fixture counts and ladder size curves."""
    policy = policy or Policy.from_manifest(run_a.manifest)
    arms = {}
    for name, run, cond in (("a", run_a, cond_a), ("b", run_b, cond_b)):
        fr, pr = run.select(mode)
        if cond is not None:
            fr = [f for f in fr if f.get("condition") == cond]
            pr = [p for p in pr if p.get("condition") == cond]
        cl = cluster_map(fr, "fixture")
        arms[name] = (fr, score(pr, policy, cl), cl)
    clusters = {**arms["a"][2], **arms["b"][2]}

    def part(family: str | None) -> dict:
        def keep(fr, sr):
            if family is None:
                return fr, sr
            ids = {f["frame_id"] for f in fr if (f.get("family") or "table") == family}
            return [f for f in fr if f["frame_id"] in ids], [r for r in sr if r["frame_id"] in ids]
        fa, sa = keep(*arms["a"][:2])
        fb, sb = keep(*arms["b"][:2])
        common = sorted({clusters[f["frame_id"]] for f in fa} & {clusters[f["frame_id"]] for f in fb})
        if not common:
            return {"n_fixtures": 0}
        cset = set(common)
        fa = [f for f in fa if clusters[f["frame_id"]] in cset]
        fb = [f for f in fb if clusters[f["frame_id"]] in cset]
        sa = [r for r in sa if r["cluster"] in cset]
        sb = [r for r in sb if r["cluster"] in cset]
        out = {"n_fixtures": len(common), "fixtures": common,
               "a": {**summarize(fa, sa), "ci": bootstrap_ci(fa, sa, clusters, n_boot, seed)},
               "b": {**summarize(fb, sb), "ci": bootstrap_ci(fb, sb, clusters, n_boot, seed)},
               "diff": {m: paired_diff(fa, sa, fb, sb, clusters, m, n_boot, seed) for m in PAIRED_METRICS}}
        per = {}
        for c in common:
            ra = [r for r in sa if r["cluster"] == c and r["scored"]]
            rb = [r for r in sb if r["cluster"] == c and r["scored"]]
            per[c] = {"a_frames": sum(clusters[f["frame_id"]] == c for f in fa), "a_k": sum(r["exact"] for r in ra),
                      "a_n": len(ra), "b_frames": sum(clusters[f["frame_id"]] == c for f in fb),
                      "b_k": sum(r["exact"] for r in rb), "b_n": len(rb)}
        out["per_fixture"] = per
        if family == "ladder":
            sz_a, sz_b = by_field_size(sa), by_field_size(sb)
            out["ladder"] = {"a": sz_a, "b": sz_b, "a_smallest_reliable": smallest_reliable_size(sz_a),
                             "b_smallest_reliable": smallest_reliable_size(sz_b)}
        return out

    return {"mode": mode, "a": {"label": run_a.label, "condition": cond_a}, "b": {"label": run_b.label, "condition": cond_b},
            "n_boot": n_boot, "all": part(None), "table": part("table"), "ladder": part("ladder")}


# ---------- multi-frame voting (E032) ----------

def vote_rows(srows: list, min_share: float = 0.6) -> list:
    """One decision per (cluster, field) from every frame that showed it.

    Candidates are accepted, non-empty reads. The most common candidate is output when it holds at least
    `min_share` of the frames that showed the field; otherwise the field abstains. Ties abstain.
    Pure post-processing of stored predictions: no inference."""
    groups: dict = {}
    for r in srows:
        if r["scored"]:
            groups.setdefault((r["cluster"], r["field"]), []).append(r)
    out = []
    for (cl, field), rows in sorted(groups.items()):
        counts: dict = {}
        for r in rows:
            if r["accepted"] and r["pred"]:
                counts[r["pred"]] = counts.get(r["pred"], 0) + 1
        ranked = sorted(counts.items(), key=lambda kv: -kv[1])
        win = None
        if ranked and ranked[0][1] / len(rows) >= min_share and (len(ranked) == 1 or ranked[1][1] < ranked[0][1]):
            win = ranked[0][0]
        gt = rows[0]["gt"]
        if any(r["gt"] != gt for r in rows):
            raise ValueError(f"conflicting ground truth for {cl}/{field}")
        out.append({"cluster": cl, "field": field, "kind": rows[0]["kind"], "n_frames": len(rows), "gt": gt,
                    "pred": win, "abstain": win is None, "exact": win == gt,
                    "silent_wrong": win is not None and win != gt})
    return out


def _vote_stats(vrows: list) -> dict:
    n = len(vrows)
    out_n = sum(not v["abstain"] for v in vrows)
    return {"fields": n, "exact": sum(v["exact"] for v in vrows) / n if n else float("nan"),
            "coverage": out_n / n if n else float("nan"),
            "silent_wrong_rate": sum(v["silent_wrong"] for v in vrows) / n if n else float("nan")}


def vote_summary(run: Run, policy: Policy | None = None, min_share: float = 0.6, cluster_by: str = "fixture",
                 n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> dict:
    """Single-frame vs voted results for the pipeline mode, per kind, with cluster-bootstrap 95% intervals."""
    policy = policy or Policy.from_manifest(run.manifest)
    fr, srows, _ = _mode_rows(run, "pipeline", policy, cluster_by)
    vrows = vote_rows(srows, min_share)
    rng = np.random.default_rng(seed)

    def ci(rows, key_fn):
        cls = sorted({r["cluster"] for r in rows})
        if len(cls) < 2:
            return [float("nan"), float("nan")]
        by = {c: [r for r in rows if r["cluster"] == c] for c in cls}
        vals = []
        for _ in range(n_boot):
            pick = rng.choice(len(cls), len(cls))
            sample = [r for i in pick for r in by[cls[i]]]
            vals.append(key_fn(sample))
        return [_pct(np.array(vals), 2.5), _pct(np.array(vals), 97.5)]

    def single(rows):
        sc = [r for r in rows if r["scored"]]
        n = len(sc)
        return {"fields": n, "exact": sum(r["exact"] for r in sc) / n if n else float("nan"),
                "coverage": sum(r["accepted"] for r in sc) / n if n else float("nan"),
                "silent_wrong_rate": sum(r["accepted"] and not r["exact"] for r in sc) / n if n else float("nan")}

    res = {"label": run.label, "source": run.source, "min_share": min_share, "policy": asdict(policy), "by_kind": {}}
    kinds = sorted({v["kind"] for v in vrows}) + ["all"]
    for k in kinds:
        sv = [r for r in srows if r["scored"] and (k == "all" or r["kind"] == k)]
        vv = [v for v in vrows if k == "all" or v["kind"] == k]
        s, v = single(sv), _vote_stats(vv)
        s["exact_ci"] = ci(sv, lambda x: single(x)["exact"])
        s["silent_wrong_ci"] = ci(sv, lambda x: single(x)["silent_wrong_rate"])
        v["exact_ci"] = ci(vv, lambda x: _vote_stats(x)["exact"])
        v["silent_wrong_ci"] = ci(vv, lambda x: _vote_stats(x)["silent_wrong_rate"])
        res["by_kind"][k] = {"single_frame": s, "voted": v}
    res["voted_errors"] = [v for v in vrows if v["silent_wrong"]]
    return res
