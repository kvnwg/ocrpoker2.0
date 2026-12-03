import numpy as np

from ocrbench.confidence import auroc, confidence_metrics, ece, risk_coverage


def test_auroc_perfect_random_and_ties():
    assert auroc(np.array([.9, .8, .2, .1]), np.array([True, True, False, False])) == 1.0
    assert auroc(np.array([.1, .2, .8, .9]), np.array([True, True, False, False])) == 0.0
    assert auroc(np.array([.5, .5, .5, .5]), np.array([True, True, False, False])) == 0.5
    assert np.isnan(auroc(np.array([.5, .6]), np.array([True, True])))


def test_ece_calibrated_vs_overconfident():
    s = np.full(100, 0.95)
    assert ece(s, np.array([True] * 95 + [False] * 5)) < 0.01
    assert ece(s, np.array([True] * 50 + [False] * 50)) > 0.4


def test_metrics_exclude_missing_and_risk_coverage_monotone():
    rows = [{"missing": False, "conf": c, "exact": e} for c, e in
            [(.99, True), (.9, True), (.6, False), (.3, False)]] + [{"missing": True, "conf": 0, "exact": False}]
    m = confidence_metrics(rows)
    assert m["n_scored"] == 4 and m["auroc_conf_vs_correct"] == 1.0
    cov = [r["coverage"] for r in m["risk_coverage"]]
    assert cov == sorted(cov, reverse=True)
