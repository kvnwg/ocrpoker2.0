import numpy as np
import pytest

from ocrbench.ocr import ENGINES
from ocrbench.ocr.crnn import CHARSET, IN_H, MAX_W, to_input


def test_to_input_shape_and_range():
    x = to_input(np.full((64, 300, 3), 200, np.uint8))
    assert x.shape == (IN_H, 150) and x.dtype == np.float32 and 0 <= x.min() <= x.max() <= 1
    assert to_input(np.zeros((10, 5000), np.uint8)).shape[1] == MAX_W


def test_registered_and_unavailable_without_model(tmp_path, monkeypatch):
    monkeypatch.setenv("OCRBENCH_CRNN_MODEL", str(tmp_path / "missing.pt"))
    ok, msg = ENGINES["crnn-poc"]().available()
    assert not ok


def test_greedy_decode_collapses_repeats_and_blanks():
    torch = pytest.importorskip("torch")
    from ocrbench.ocr.crnn import greedy_decode
    seq = [CHARSET.index("1") + 1, CHARSET.index("1") + 1, 0, CHARSET.index("1") + 1, CHARSET.index(",") + 1]
    logits = torch.full((1, len(seq), len(CHARSET) + 1), -10.0)
    for t, c in enumerate(seq):
        logits[0, t, c] = 10.0
    assert greedy_decode(logits)[0][0] == "11,"
