"""pilot-eval: ingest once, run each available engine, write runs and a comparison. Fake engines only."""
import cv2
import numpy as np
import pytest

from ocrbench import cli
from ocrbench import degrade as D
from ocrbench import fixtures as F
from ocrbench import pilot as P
from ocrbench import store
from ocrbench.ocr import ENGINES, OCREngine


class Fake(OCREngine):
    name = "fake"

    def recognize(self, crop_bgr, kind):
        return {"amount": "1,234", "rank": "Q", "name": "Cedar"}[kind], 0.9


class FakeB(Fake):
    name = "fake-b"


class Missing(Fake):
    name = "fake-missing"

    def available(self):
        return False, "not installed here"


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setitem(ENGINES, "fake", Fake)
    monkeypatch.setitem(ENGINES, "fake-b", FakeB)
    monkeypatch.setitem(ENGINES, "tesseract+wl", FakeB)
    monkeypatch.setitem(ENGINES, "tesseract", Fake)
    monkeypatch.setitem(ENGINES, "rapidocr-rec", Missing)
    monkeypatch.setitem(ENGINES, "applevision", Missing)
    root = tmp_path / "sessions"
    sdir = P.setup_session(root, "A-pilot-0")
    ph = sdir / "photos"
    n = 0
    for b in P.PILOT0[:2]:
        for i, (fam, fid) in enumerate(P._cards(b["cards"])):
            cv2.imwrite(str(ph / b["folder"] / f"{i}.png"), D.apply(F.render(fid, fam), D.Degradation(), seed=fid))
            n += 1
    cv2.imwrite(str(ph / "rig.png"), np.full((600, 800, 3), 90, np.uint8))
    (ph / "videos" / "V1.mov").write_bytes(b"x")
    return {"root": root, "ds": tmp_path / "ds", "res": tmp_path / "res", "n": n}


def _args(env, *extra):
    return ["pilot-eval", "--root", str(env["root"]), "--dataset", str(env["ds"]), "--results", str(env["res"]), *extra]


def test_pilot_eval_full_flow(env, capsys):
    assert cli.main(_args(env)) == 0
    out = capsys.readouterr().out
    assert "Skipping applevision: not installed here" in out and "Skipping rapidocr-rec" in out
    sess = env["ds"] / "physical" / "A-pilot-0"
    assert sess.exists()
    assert "A-pilot-0" in (env["ds"] / "splits.json").read_text()
    runs = env["res"] / "runs"
    assert sorted(p.name for p in runs.iterdir()) == ["a-pilot-0_tesseract", "a-pilot-0_tesseract-wl"]
    for d in runs.iterdir():
        assert (d / "REPORT.md").exists()
        r = store.load_run(d)
        names = {f["frame_id"] for f in r.frames}
        assert names and not any("rig" in x for x in names)
        assert len({f["frame_id"] for f in r.frames if f["mode"] == "pipeline"}) == env["n"]
    assert (env["res"] / "A-PILOT-0_COMPARE.md").exists()
    assert "—" not in out and "–" not in out

    # second call: no re-ingest, refuses to overwrite runs
    assert cli.main(_args(env)) == 1
    assert "use --force" in capsys.readouterr().out
    assert cli.main(_args(env, "--force")) == 0
    assert "Reusing ingested session" in capsys.readouterr().out


def test_engine_filter_and_unavailable(env, capsys):
    assert cli.main(_args(env, "--engines", "fake-b")) == 0
    assert [p.name for p in (env["res"] / "runs").iterdir()] == ["a-pilot-0_fake-b"]
    assert cli.main(_args(env, "--engines", "applevision")) == 2
    assert cli.main(_args(env, "--engines", "nope")) == 2


def test_rig_photo_ignored_by_pilot_check(env):
    for b in P.PILOT0[2:]:
        for i, (fam, fid) in enumerate(P._cards(b["cards"])):
            cv2.imwrite(str(env["root"] / "A-pilot-0" / "photos" / b["folder"] / f"{i}.png"),
                        D.apply(F.render(fid, fam), D.Degradation(), seed=fid))
    rep = P.check_session(env["root"], "A-pilot-0")
    assert rep["ready"] and rep["warnings"] == 0
