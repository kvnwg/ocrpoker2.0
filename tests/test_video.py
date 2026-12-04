"""Video path (E016): windows from per-frame ids, steady-middle picks, extraction, HLG conversion."""
import cv2
import numpy as np

from ocrbench import degrade as D
from ocrbench import fixtures as F
from ocrbench import video as V


def _rows(seq):
    """seq of (family, fid or None, count) -> scan rows."""
    rows, i = [], 0
    for fam, fid, n in seq:
        for _ in range(n):
            rows.append({"i": i, "t": i / 30, "markers": 4 if fid is not None else 0, "family": fam, "fid": fid})
            i += 1
    return rows


def test_windows_drop_blips_and_merge_split_cards():
    rows = _rows([("table", 0, 19), (None, None, 1), ("table", 0, 21), ("table", 1, 1), (None, None, 1), ("table", 1, 119),
                  ("ladder", None, 1), ("ladder", 0, 120), (None, None, 29)])
    w = V.windows(rows)
    assert [(x["family"], x["fid"]) for x in w] == [("table", 0), ("table", 1), ("ladder", 0)]
    assert w[0]["n_identified"] == 40 and w[0]["first"] == 0 and w[0]["last"] == 40
    assert w[1]["n_identified"] == 119      # the one-frame blip at the change is dropped


def test_pick_stays_in_the_middle():
    w = {"frames": list(range(100, 220))}
    p = V.pick(w, k=5, middle=0.5)
    assert len(p) == 5 and min(p) >= 130 and max(p) <= 190 and p == sorted(p)


def test_video_samples_end_to_end(tmp_path):
    path = tmp_path / "v.avi"
    cards = [("table", 0), ("table", 3), ("ladder", 1)]
    frames = {c: cv2.resize(D.apply(F.render(c[1], c[0]), D.Degradation(), seed=1), (1280, 720)) for c in cards}
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 30, (1280, 720))
    for c in cards:
        for _ in range(30):
            vw.write(frames[c])
    vw.release()
    samples, rec = V.video_samples(path, tmp_path / "frames", "S", "dist-40_yaw-0", k=3)
    assert [(w["family"], w["fid"]) for w in rec["windows"]] == cards
    assert len(samples) == 9 and all(s.condition == "video" for s in samples)
    assert samples[0].setup["dist"] == "40" and samples[0].setup["capture"] == "video"
    img, H = samples[0].loader()
    assert H is None and img.shape == (720, 1280, 3)


def test_hlg_to_sdr_monotonic_and_range():
    sig = np.linspace(0, 1, 11)
    rgb = (np.repeat(sig[:, None], 3, 1)[None] * 65535).astype(np.uint16)
    out = V.hlg_to_sdr(rgb)[0, :, 1].astype(int)
    assert out[0] == 0 and out[-1] == 255 and all(a <= b for a, b in zip(out, out[1:]))
