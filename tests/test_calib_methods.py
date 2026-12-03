import numpy as np

from ocrbench import calib_methods as CM


def test_pav_is_monotone_and_fits_blocks():
    hi, vals = CM.pav_fit(np.array([1, 2, 3, 4, 5.0]), np.array([0, 1, 0, 1, 1.0]))
    assert np.all(np.diff(vals) >= 0)
    p = CM.pav_predict((hi, vals), np.array([1, 2, 3, 4, 5.0]))
    assert np.allclose(p, [0, 0.5, 0.5, 1, 1])


def test_logreg_recovers_known_model():
    rng = np.random.default_rng(0)
    x = rng.normal(size=20000)
    y = (rng.random(20000) < 1 / (1 + np.exp(-(0.5 + 2 * x)))).astype(float)
    w = CM.logreg_fit(x[:, None], y, l2=0.0)
    assert abs(w[0] - 0.5) < 0.08 and abs(w[1] - 2) < 0.12


def test_hist_and_threshold():
    s = np.linspace(0, 1, 1000)
    y = (s > 0.5).astype(float)
    p = CM.hist_predict(CM.hist_fit(s, y, 10), s)
    assert p[s < 0.4].max() < 0.1 and p[s > 0.6].min() > 0.9
    t = CM.threshold_for(np.array([0.9, 0.8, 0.8, 0.3]), np.array([1, 1, 0, 1.0]), 0.99)
    assert t == 0.9
    assert CM.threshold_for(np.array([0.5]), np.array([0.0]), 0.99) == float("inf")


def test_compare_fixes_miscalibration_but_not_ranking():
    rng = np.random.default_rng(3)
    rows = []
    for c in range(24):
        for _ in range(150):
            q = rng.random()
            ok = bool(rng.random() < 0.5 + 0.45 * q)          # true accuracy 0.5..0.95
            rows.append({"cluster": f"c{c}", "scored": True, "missing": False, "exact": ok, "conf": 0.9 + 0.1 * q,
                         "kind": "amount", "pred": "1,000", "valid": True})
    res = CM.compare(rows, folds=4, target=0.9, n_boot=200)
    m = res["methods"]
    assert m["raw"]["ece"] > 0.15 and m["isotonic"]["ece"] < 0.05 and m["platt"]["ece"] < 0.05
    assert m["isotonic"]["brier_vs_raw_ci"][1] < 0
    assert abs(m["platt"]["auroc"] - m["raw"]["auroc"]) < 0.02
