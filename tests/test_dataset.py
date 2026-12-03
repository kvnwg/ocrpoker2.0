import json

import cv2
import pytest

from ocrbench import dataset as DS
from ocrbench import fixtures as F

BASE = {"session_id": "s1", "date": "2026-12-04", "source": "controlled-fixture", "camera_model": "iPhone",
        "capture_mode": "native-app", "lens": "1x", "format": "HEIC", "display_device": "mon", "display_resolution": "1920x1080",
        "display_brightness_pct": 100, "refresh_hz": 60, "ambient_lighting": "room", "mount": "tripod", "ae_af_locked": True}
HUB = {**BASE, "session_id": "hub1", "source": "testing-hub",
       "provenance": {"authorization_ref": "RA-2026-001", "support_ticket": "SUP-2026-847291-TRX", "scope": "Testing Hub only",
                      "recorded_by": "k", "recording_date": "2026-12-04", "environment": "Testing Hub",
                      "public_games": False, "contains_other_users_private_info": False}}


def _src(tmp_path, name="src"):
    d = tmp_path / name / "dist-40_yaw-0"
    d.mkdir(parents=True)
    cv2.imwrite(str(d / "a.png"), F.render(1))
    return tmp_path / name


def test_ingest_and_validate(tmp_path):
    root = tmp_path / "ds"
    DS.ingest(_src(tmp_path), root / "physical", BASE)
    DS.assign_split(root, "s1", "train")
    r = DS.validate_dataset(root)
    assert r["ok"], r
    idx = json.loads((root / "physical" / "s1" / "index.jsonl").read_text().splitlines()[0])
    assert idx["setup"] == {"dist": "40", "yaw": "0"}


def test_session_immutable_and_split_permanent(tmp_path):
    root = tmp_path / "ds"
    DS.ingest(_src(tmp_path), root / "physical", BASE)
    with pytest.raises(FileExistsError):
        DS.ingest(_src(tmp_path, "src2"), root / "physical", BASE)
    DS.assign_split(root, "s1", "heldout")
    with pytest.raises(ValueError):
        DS.assign_split(root, "s1", "train")


def test_leakage_detected_across_splits(tmp_path):
    root = tmp_path / "ds"
    DS.ingest(_src(tmp_path), root / "physical", BASE)
    DS.ingest(_src(tmp_path, "src2"), root / "physical", {**BASE, "session_id": "s2"})
    DS.assign_split(root, "s1", "train")
    DS.assign_split(root, "s2", "heldout")
    r = DS.validate_dataset(root)
    assert not r["ok"] and any("LEAKAGE" in e for e in r["errors"])


def test_testing_hub_requires_provenance_and_scope(tmp_path):
    assert DS.validate_session_meta(HUB) == []
    bad = json.loads(json.dumps(HUB))
    bad["provenance"]["public_games"] = True
    assert any("public_games" in e for e in DS.validate_session_meta(bad))
    bad = json.loads(json.dumps(HUB))
    del bad["provenance"]["support_ticket"]
    assert any("support_ticket" in e for e in DS.validate_session_meta(bad))
    bad = json.loads(json.dumps(HUB))
    bad["provenance"]["environment"] = "Production"
    assert any("Testing Hub" in e for e in DS.validate_session_meta(bad))


def test_annotation_validation():
    ok = {"image": "a.png", "annotator": "k", "fields": [{"name": "n", "kind": "name", "polygon": [[0, 0]] * 4, "legible": True, "text": "x"}]}
    assert DS.validate_annotation(ok) == []
    bad = {"image": "a.png", "fields": [{"name": "n", "kind": "name", "polygon": [[0, 0]] * 3, "legible": True}]}
    assert len(DS.validate_annotation(bad)) >= 2
