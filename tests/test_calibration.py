import cv2
import pytest

from ocrbench import calibration as C
from ocrbench import degrade as D
from ocrbench import fixtures as F


@pytest.mark.parametrize("deg", [D.Degradation(), D.Degradation(tilt_deg=40), D.Degradation(glare=1.0),
                                 D.Degradation(blur_sigma=3.0), D.Degradation(scale=0.3)])
def test_calibrates_and_decodes(deg):
    fr = D.apply(F.render(11), deg, seed=3)
    c = C.calibrate(fr)
    assert c.ok and c.n_markers >= 3
    assert c.rms_px < 3.0
    can = C.warp_to_canonical(fr, c.H)
    assert F.decode_id_from_canonical(cv2.cvtColor(can, cv2.COLOR_BGR2GRAY)) == 11


def test_geometry_metrics_track_tilt():
    flat = C.calibrate(D.apply(F.render(2), D.Degradation(), seed=1)).metrics
    tilt = C.calibrate(D.apply(F.render(2), D.Degradation(tilt_deg=40), seed=1)).metrics
    assert abs(flat["keystone_v"] - 1) < 0.02 and flat["max_corner_angle_dev_deg"] < 1
    assert abs(tilt["keystone_v"] - 1) > 0.15 and tilt["max_corner_angle_dev_deg"] > 10


def test_fails_cleanly_without_markers():
    import numpy as np
    c = C.calibrate(np.full((480, 640, 3), 90, np.uint8))
    assert not c.ok and c.error
