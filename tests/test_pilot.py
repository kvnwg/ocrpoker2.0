"""Pilot-0 helpers: folder setup and the pre-send photo check, on simulated 'photos'."""
import cv2

from ocrbench import degrade as D
from ocrbench import fixtures as F
from ocrbench import pilot as P


def _shoot(path, fam, fid, **kw):
    cv2.imwrite(str(path), D.apply(F.render(fid, fam), D.Degradation(**kw), seed=fid))


def test_setup_creates_exact_folders_and_shotlist(tmp_path):
    sdir = P.setup_session(tmp_path, "S")
    for b in P.PILOT0:
        assert (sdir / "photos" / b["folder"]).is_dir()
    assert (sdir / "photos" / "videos").is_dir() and (sdir / "session.json").exists()
    shot = (sdir / "SHOTLIST.md").read_text()
    assert "Total: 32 photos." in shot and 'ocrbench display --ids "0-5,ladder:0-2" --manual' in shot
    assert (sdir / "fixtures" / "fixtures_manifest.json").exists()


def test_check_counts_identifies_and_flags(tmp_path):
    sdir = P.setup_session(tmp_path, "S")
    ph = sdir / "photos"
    for b in P.PILOT0:
        for i, (fam, fid) in enumerate(P._cards(b["cards"])):
            _shoot(ph / b["folder"] / f"{i}.png", fam, fid)
    (ph / "videos" / "V1.mov").write_bytes(b"x")
    rep = P.check_session(tmp_path, "S")
    assert rep["ready"] and rep["problems"] == 0 and rep["warnings"] == 0
    assert all(b["identified"] == b["expected"] for b in rep["blocks"])

    a = ph / P.PILOT0[0]["folder"]
    (a / "0.png").unlink()                                              # missing photo
    _shoot(a / "1.png", "table", 1, scale=1.3, tilt_deg=10)             # card partly cut off (2 of 4 corners)
    _shoot(ph / P.PILOT0[5]["folder"] / "0.png", "table", 0)            # wrong card in the glare block
    rep = P.check_session(tmp_path, "S")
    text = P.render_check(rep)
    assert not rep["ready"]
    blk = rep["blocks"][0]
    assert blk["photos"] == 8 and "table 0" in blk["missing_cards"] and blk["not_identified"]
    assert "table 0" in rep["blocks"][5]["extra_cards"]
    assert "Not ready yet" in text and "corner markers found" in text and "RETAKE" in text
    assert rep["blocks"][0]["problem"] and not rep["blocks"][6]["problem"]
