"""Confidence-calibration methods and their comparison (v2 approval, point 8).

Each method maps an engine's raw confidence (plus simple features, for one method) to an estimated
probability that the decoded field is exactly right. Methods are compared out of sample with
grouped cross-fitting: folds are whole clusters (fixtures), so no fixture's text is on both sides.

Nothing is selected here. Calibration fitted on simulated frames does not transfer to photos, so
the choice waits for physical train and val sessions; this module is the instrument.

Note: global monotone maps (histogram, Platt, isotonic) cannot change the order of reads, so they
leave AUROC and the accept/reject frontier essentially unchanged; they only make the numbers mean
what they say. Only per-kind and feature-based methods can change which reads get accepted.
"""
from __future__ import annotations

import numpy as np

from . import metrics as M
from .confidence import auroc, ece
from .grammar import FixtureV1Grammar

EPS = 1e-4
METHODS = ("raw", "hist10", "platt", "isotonic", "platt_per_kind", "isotonic_per_kind", "logistic_features")
KINDS = ("amount", "name", "rank")


# ---------------- primitives ----------------

def _logit(p):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return np.log(p / (1 - p))


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -50, 50)))


def logreg_fit(X, y, l2: float = 1.0, iters: int = 100) -> np.ndarray:
    """L2-regularised logistic regression by Newton steps (intercept unpenalised)."""
    X1 = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    w = np.zeros(X1.shape[1])
    R = np.eye(len(w)) * l2
    R[0, 0] = 0.0
    for _ in range(iters):
        p = _sigmoid(X1 @ w)
        g = X1.T @ (p - y) + R @ w
        Hs = X1.T @ (X1 * (p * (1 - p))[:, None]) + R + 1e-9 * np.eye(len(w))
        step = np.linalg.solve(Hs, g)
        w -= step
        if np.max(np.abs(step)) < 1e-9:
            break
    return w


def logreg_predict(w, X) -> np.ndarray:
    return _sigmoid(np.column_stack([np.ones(len(X)), np.asarray(X, float)]) @ w)


def pav_fit(x, y):
    """Isotonic (non-decreasing) regression by pool-adjacent-violators.
    Returns (block upper bounds, block values) of a right-continuous step function."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ux, inv = np.unique(x, return_inverse=True)
    sums = np.bincount(inv, weights=y)
    cnts = np.bincount(inv).astype(float)
    vals, wts, hi = [], [], []
    for i in range(len(ux)):
        vals.append(sums[i] / cnts[i])
        wts.append(cnts[i])
        hi.append(ux[i])
        while len(vals) > 1 and vals[-2] > vals[-1]:
            w = wts[-2] + wts[-1]
            v = (vals[-2] * wts[-2] + vals[-1] * wts[-1]) / w
            h = hi[-1]
            vals.pop(), wts.pop(), hi.pop()
            vals[-1], wts[-1], hi[-1] = v, w, h
    return np.array(hi), np.array(vals)


def pav_predict(model, s) -> np.ndarray:
    hi, vals = model
    idx = np.clip(np.searchsorted(hi, np.asarray(s, float), side="left"), 0, len(vals) - 1)
    return vals[idx]


def hist_fit(s, y, bins: int = 10):
    """Equal-mass histogram binning with Laplace smoothing."""
    s, y = np.asarray(s, float), np.asarray(y, float)
    edges = np.unique(np.quantile(s, np.linspace(0, 1, bins + 1))) if len(s) else np.array([0.0, 1.0])
    if len(edges) < 2:
        edges = np.array([edges[0] - 1e-9, edges[0] + 1e-9])
    idx = np.clip(np.searchsorted(edges, s, side="right") - 1, 0, len(edges) - 2)
    k = np.bincount(idx, weights=y, minlength=len(edges) - 1)
    n = np.bincount(idx, minlength=len(edges) - 1)
    return edges, (k + 1) / (n + 2)


def hist_predict(model, s) -> np.ndarray:
    edges, vals = model
    return vals[np.clip(np.searchsorted(edges, np.asarray(s, float), side="right") - 1, 0, len(vals) - 1)]


def threshold_for(p, y, target: float) -> float:
    """Lowest threshold whose accepted accuracy on (p, y) reaches target (inf if none).
    Ties are accepted or rejected together."""
    p, y = np.asarray(p, float), np.asarray(y, float)
    if len(p) == 0:
        return float("inf")
    order = np.argsort(-p, kind="mergesort")
    ps, ys = p[order], y[order]
    cum = np.cumsum(ys) / np.arange(1, len(ys) + 1)
    run_end = np.r_[ps[1:] != ps[:-1], True]
    ok = np.flatnonzero(run_end & (cum >= target))
    return float(ps[ok[-1]]) if len(ok) else float("inf")


# ---------------- methods ----------------

def _fit_predict_1d(name, s_tr, y_tr, s_te):
    if name == "raw":
        return np.clip(s_tr, 0, 1), np.clip(s_te, 0, 1)
    if name == "hist10":
        m = hist_fit(s_tr, y_tr, 10)
        return hist_predict(m, s_tr), hist_predict(m, s_te)
    if name == "platt":
        w = logreg_fit(_logit(s_tr)[:, None], y_tr)
        return logreg_predict(w, _logit(s_tr)[:, None]), logreg_predict(w, _logit(s_te)[:, None])
    if name == "isotonic":
        m = pav_fit(s_tr, y_tr)
        return pav_predict(m, s_tr), pav_predict(m, s_te)
    raise ValueError(name)


def _features(rows) -> np.ndarray:
    cols = [_logit([r["conf"] for r in rows]), np.array([1.0 if r["valid"] else 0.0 for r in rows])]
    for k in KINDS[1:]:
        cols.append(np.array([1.0 if r["kind"] == k else 0.0 for r in rows]))
    return np.column_stack(cols)


def fit_predict(method: str, train: list, test: list) -> tuple[np.ndarray, np.ndarray]:
    s_tr = np.array([r["conf"] for r in train], float)
    y_tr = np.array([r["exact"] for r in train], float)
    s_te = np.array([r["conf"] for r in test], float)
    if method in ("raw", "hist10", "platt", "isotonic"):
        return _fit_predict_1d(method, s_tr, y_tr, s_te)
    if method.endswith("_per_kind"):
        base = method[: -len("_per_kind")]
        p_tr, p_te = _fit_predict_1d(base, s_tr, y_tr, s_te)   # global fit as fallback
        k_tr = np.array([r["kind"] for r in train])
        k_te = np.array([r["kind"] for r in test])
        for k in np.unique(k_tr):
            mtr, mte = k_tr == k, k_te == k
            if mtr.sum() < 30 or len(np.unique(y_tr[mtr])) < 2:
                continue
            a, b = _fit_predict_1d(base, s_tr[mtr], y_tr[mtr], s_te[mte])
            p_tr[mtr], p_te[mte] = a, b
        return p_tr, p_te
    if method == "logistic_features":
        w = logreg_fit(_features(train), y_tr)
        return logreg_predict(w, _features(train)), logreg_predict(w, _features(test))
    raise ValueError(f"unknown method {method}")


# ---------------- comparison ----------------

def _point(p, y, acc) -> dict:
    yb = y.astype(bool)
    pc = np.clip(p, EPS, 1 - EPS)
    return {"ece": ece(p, yb), "brier": float(np.mean((p - y) ** 2)),
            "nll": float(-np.mean(y * np.log(pc) + (1 - y) * np.log(1 - pc))), "auroc": auroc(p, yb),
            "coverage": float(acc.mean()), "accepted_acc": float(y[acc].mean()) if acc.any() else float("nan"),
            "mean_p": float(p.mean())}


def compare(srows: list, folds: int = 4, seed: int = 0, target: float = 0.99, n_boot: int = 1000) -> dict:
    rows = []
    for r in srows:
        if not r["scored"] or r["missing"]:
            continue
        v = r.get("valid")
        if v is None:
            v = FixtureV1Grammar.is_valid(r["kind"], r["pred"])
        rows.append({**r, "valid": bool(v)})
    if not rows:
        return {"n": 0}
    clusters = sorted({r["cluster"] for r in rows})
    folds = max(2, min(folds, len(clusters)))
    order = np.random.default_rng(seed).permutation(len(clusters))
    fold_of = {clusters[i]: k % folds for k, i in enumerate(order)}
    fold = np.array([fold_of[r["cluster"]] for r in rows])
    y = np.array([r["exact"] for r in rows], float)
    cidx = {c: i for i, c in enumerate(clusters)}
    ci_row = np.array([cidx[r["cluster"]] for r in rows])
    C = len(clusters)
    W = np.random.default_rng(seed + 1).multinomial(C, np.full(C, 1.0 / C), size=n_boot).astype(float)
    n_c = np.bincount(ci_row, minlength=C).astype(float)

    def per_cluster(v):
        return np.bincount(ci_row, weights=np.asarray(v, float), minlength=C)

    out, boot_brier = {}, {}
    for m in METHODS:
        p = np.zeros(len(rows))
        acc = np.zeros(len(rows), bool)
        for k in range(folds):
            te = fold == k
            tr = ~te
            if not te.any() or not tr.any():
                continue
            p_tr, p_te = fit_predict(m, [rows[i] for i in np.flatnonzero(tr)], [rows[i] for i in np.flatnonzero(te)])
            p[te] = p_te
            acc[te] = p_te >= threshold_for(p_tr, y[tr], target)
        res = _point(p, y, acc)
        se_c, acc_c, ok_c = per_cluster((p - y) ** 2), per_cluster(acc), per_cluster(acc & (y > 0.5))
        with np.errstate(invalid="ignore", divide="ignore"):
            bb = (W @ se_c) / (W @ n_c)
            cov = (W @ acc_c) / (W @ n_c)
            aacc = (W @ ok_c) / (W @ acc_c)
        boot_brier[m] = bb
        res["brier_ci"] = [float(np.nanpercentile(bb, 2.5)), float(np.nanpercentile(bb, 97.5))]
        res["coverage_ci"] = [float(np.nanpercentile(cov, 2.5)), float(np.nanpercentile(cov, 97.5))]
        res["accepted_acc_ci"] = [float(np.nanpercentile(aacc, 2.5)), float(np.nanpercentile(aacc, 97.5))] \
            if np.isfinite(aacc).any() else [float("nan"), float("nan")]
        out[m] = res
    for m in METHODS:
        d = boot_brier[m] - boot_brier["raw"]
        out[m]["brier_vs_raw"] = out[m]["brier"] - out["raw"]["brier"]
        out[m]["brier_vs_raw_ci"] = [float(np.nanpercentile(d, 2.5)), float(np.nanpercentile(d, 97.5))]
    return {"n": len(rows), "n_clusters": C, "folds": folds, "target": target, "base_rate": float(y.mean()),
            "methods": out}


def compare_run(run, mode: str = "pipeline", folds: int = 4, target: float = 0.99, seed: int = 0,
                n_boot: int = 1000) -> dict:
    fr, pr = run.select(mode)
    cl = M.cluster_map(fr)
    sr = M.score(pr, M.Policy.from_manifest(run.manifest), cl)
    res = compare(sr, folds, seed, target, n_boot)
    res.update(label=run.label, source=run.source, mode=mode, engine=(run.manifest.get("pipeline") or {}).get("engine"))
    return res


def render(res: dict) -> str:
    from .report import SOURCE_BANNER
    if not res.get("n"):
        return f"## Confidence calibration: {res.get('label')}\n\nNo scored, non-missing reads."
    t = res["target"]

    def pc(v):
        return f"{100 * v:.1f}%" if v == v else "n/a"

    def rng(c, scale=100, nd=1, sign=False):
        f = f"{{:{'+' if sign else ''}.{nd}f}}"
        return f" [{f.format(scale * c[0])}, {f.format(scale * c[1])}]" if c and c[0] == c[0] else ""

    lines = [f"## Confidence calibration: {res['label']} ({res['engine']}, {res['mode']})", "",
             SOURCE_BANNER.get(res["source"], res["source"]), "",
             f"{res['n']} non-missing reads, base accuracy {pc(res['base_rate'])}, {res['n_clusters']} fixture "
             f"clusters, {res['folds']} grouped folds (out-of-fold predictions). Threshold for the {pc(t)} target "
             "is chosen on the training folds and applied to the held-out fold. Brier x1000.", "",
             f"| method | ECE | Brier [95% CI] | vs raw [95% CI] | NLL | AUROC | coverage at {pc(t)} target | accepted accuracy |",
             "|---|---|---|---|---|---|---|---|"]
    for m, r in res["methods"].items():
        lines.append(f"| {m} | {r['ece']:.3f} | {1000 * r['brier']:.1f}{rng(r['brier_ci'], 1000)} | "
                     f"{1000 * r['brier_vs_raw']:+.1f}{rng(r['brier_vs_raw_ci'], 1000, sign=True)} | {r['nll']:.3f} | "
                     f"{r['auroc']:.3f} | {pc(r['coverage'])}{rng(r['coverage_ci'])} | "
                     f"{pc(r['accepted_acc'])}{rng(r['accepted_acc_ci'])} |")
    lines += ["", "Selection deferred: these fits are on simulated frames. Choose on physical train/val sessions."
              if res["source"] == "simulated" else "Choose on val sessions; confirm once on held-out."]
    return "\n".join(lines)
