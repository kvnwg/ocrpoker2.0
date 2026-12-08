"""Dataset ingestion, provenance checks, split-leakage validation.

Layout (see DATASETS.md):
  datasets/physical/<session_id>/session.json
  datasets/physical/<session_id>/images/<setup-folder>/<files>
  datasets/physical/<session_id>/videos/<files>
  datasets/physical/<session_id>/annotations/<image_stem>.json   (Testing Hub frames)
  datasets/splits.json   {"train": [...session ids], "val": [...], "heldout": [...]}

Splits are assigned per RECORDING SESSION, never per image.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

from .capture import IMAGE_EXT, VIDEO_EXT, parse_setup, read_exif

REQUIRED_SESSION = ["session_id", "date", "source", "camera_model", "capture_mode", "lens", "format",
                    "display_device", "display_resolution", "display_brightness_pct", "refresh_hz",
                    "ambient_lighting", "mount", "ae_af_locked"]
SOURCES = ("controlled-fixture", "testing-hub")
REQUIRED_PROVENANCE = ["authorization_ref", "support_ticket", "scope", "recorded_by", "recording_date"]
SPLITS = ("train", "val", "heldout")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ingest(src: Path, dest_root: Path, session: dict) -> Path:
    """Copy files into a session folder, hash them, read EXIF, write index.jsonl."""
    errs = validate_session_meta(session)
    if errs:
        raise ValueError("invalid session metadata: " + "; ".join(errs))
    sdir = Path(dest_root) / session["session_id"]
    if sdir.exists():
        raise FileExistsError(f"session already exists (sessions are immutable): {sdir}")
    (sdir / "images").mkdir(parents=True)
    (sdir / "videos").mkdir()
    (sdir / "annotations").mkdir()
    (sdir / "session.json").write_text(json.dumps(session, indent=2))
    index = []
    src = Path(src)
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        ext = p.suffix.lower()
        if ext in IMAGE_EXT:
            rel = p.relative_to(src)
            dst = sdir / "images" / rel
        elif ext in VIDEO_EXT:
            rel = p.relative_to(src)
            dst = sdir / "videos" / rel
        else:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)
        rec = {"file": dst.relative_to(sdir).as_posix(), "sha256": sha256(dst), "bytes": dst.stat().st_size,
               "setup": parse_setup(rel.parent.as_posix())}
        if ext in IMAGE_EXT:
            rec["exif"] = read_exif(dst)
        index.append(rec)
    (sdir / "index.jsonl").write_text("\n".join(json.dumps(r) for r in index) + "\n")
    return sdir


def validate_session_meta(s: dict) -> list[str]:
    errs = [f"missing field: {k}" for k in REQUIRED_SESSION if k not in s]
    if s.get("source") not in SOURCES:
        errs.append(f"source must be one of {SOURCES}")
    if s.get("source") == "testing-hub":
        prov = s.get("provenance") or {}
        errs += [f"missing provenance.{k}" for k in REQUIRED_PROVENANCE if not prov.get(k)]
        if prov.get("public_games") is not False:
            errs.append("provenance.public_games must be explicitly false (public gameplay is out of scope)")
        if prov.get("contains_other_users_private_info") is not False:
            errs.append("provenance.contains_other_users_private_info must be explicitly false")
        if prov.get("environment") != "Testing Hub":
            errs.append("provenance.environment must be 'Testing Hub'")
    return errs


def validate_annotation(a: dict) -> list[str]:
    errs = []
    if "image" not in a:
        errs.append("missing image")
    for i, f in enumerate(a.get("fields", [])):
        for k in ("name", "kind", "polygon", "legible"):
            if k not in f:
                errs.append(f"field {i}: missing {k}")
        if len(f.get("polygon", [])) != 4:
            errs.append(f"field {i}: polygon needs 4 points")
        if f.get("legible") and not str(f.get("text", "")).strip():
            errs.append(f"field {i}: legible field needs text")
    if not a.get("annotator"):
        errs.append("missing annotator")
    return errs


def load_splits(dataset_root: Path) -> dict:
    p = Path(dataset_root) / "splits.json"
    return json.loads(p.read_text()) if p.exists() else {k: [] for k in SPLITS}


def assign_split(dataset_root: Path, session_id: str, split: str) -> None:
    """Assign a session to a split. Assignments are permanent; a session can never change split."""
    if split not in SPLITS:
        raise ValueError(f"split must be one of {SPLITS}")
    sp = load_splits(dataset_root)
    for k, ids in sp.items():
        if session_id in ids:
            if k == split:
                return
            raise ValueError(f"session {session_id} is already in '{k}'; moving sessions between splits is not allowed")
    sp[split].append(session_id)
    (Path(dataset_root) / "splits.json").write_text(json.dumps(sp, indent=2))


def validate_dataset(dataset_root: Path) -> dict:
    root = Path(dataset_root)
    sessions = sorted(p for p in (root / "physical").glob("*") if (p / "session.json").exists()) if (root / "physical").exists() else []
    sp = load_splits(root)
    errors, warnings = [], []
    where = {}
    for k, ids in sp.items():
        for i in ids:
            if i in where:
                errors.append(f"session {i} appears in both '{where[i]}' and '{k}'")
            where[i] = k
    hashes: dict[str, tuple[str, str]] = {}
    for sdir in sessions:
        meta = json.loads((sdir / "session.json").read_text())
        sid = meta.get("session_id", sdir.name)
        errors += [f"{sid}: {e}" for e in validate_session_meta(meta)]
        if sid not in where:
            warnings.append(f"{sid}: not assigned to a split yet")
        idx = sdir / "index.jsonl"
        if idx.exists():
            for line in idx.read_text().splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                f = sdir / r["file"]
                if not f.exists():
                    errors.append(f"{sid}: indexed file missing: {r['file']}")
                    continue
                if sha256(f) != r["sha256"]:
                    errors.append(f"{sid}: checksum mismatch: {r['file']}")
                prev = hashes.get(r["sha256"])
                if prev and where.get(prev[0]) != where.get(sid):
                    errors.append(f"LEAKAGE: identical file in sessions {prev[0]} ({where.get(prev[0])}) and {sid} ({where.get(sid)})")
                hashes.setdefault(r["sha256"], (sid, r["file"]))
        for a in (sdir / "annotations").glob("*.json") if (sdir / "annotations").exists() else []:
            errors += [f"{sid}/{a.name}: {e}" for e in validate_annotation(json.loads(a.read_text()))]
    return {"sessions": len(sessions), "split_counts": {k: len(v) for k, v in sp.items()},
            "errors": errors, "warnings": warnings, "ok": not errors}
