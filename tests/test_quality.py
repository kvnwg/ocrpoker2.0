import cv2

from ocrbench import calibration as C
from ocrbench import degrade as D
from ocrbench import fixtures as F
from ocrbench import quality as Q


def _q(deg, fid=4):
    fr = D.apply(F.render(fid), deg, seed=5)
    c = C.calibrate(fr)
    assert c.ok
    return Q.frame_quality(C.warp_to_canonical(fr, c.H), F.render(fid))


def test_edge_rise_grows_with_blur():
    a, b = _q(D.Degradation())["edge_rise_px"], _q(D.Degradation(blur_sigma=3.0))["edge_rise_px"]
    assert a < b and a < 3.0


def test_exposure_reduces_distinguishable_steps():
    base = _q(D.Degradation())["ramp_distinguishable_steps"]
    over = _q(D.Degradation(exposure_ev=2.0))["ramp_distinguishable_steps"]
    assert base == 11 and over < base


def test_glare_fraction_increases():
    assert _q(D.Degradation(glare=1.0))["glare_fraction"] > _q(D.Degradation())["glare_fraction"] + 0.001


def test_moire_metric_not_lower_with_moire():
    assert _q(D.Degradation(moire=1.0))["moire_lowfreq_rms"] >= _q(D.Degradation())["moire_lowfreq_rms"]


def test_sequence_stability_detects_hunting():
    steady = Q.sequence_stability([2.0, 2.05, 2.0, 2.02, 2.01], 0.5)
    hunt = Q.sequence_stability([2, 4, 2, 4, 2, 4], 0.5)
    assert steady["hunting_events"] == 0 and hunt["hunting_events"] >= 3
