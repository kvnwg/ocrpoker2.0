"""Pilot-0 helpers: create the session folders with exact names, and check the photos before
they are sent (counts per block, which card each photo shows, framing problems).

The check runs only marker detection and id decoding (no OCR), so it is quick on the Mac.
"""
from __future__ import annotations

import datetime as _dt
import json
from collections import Counter
from pathlib import Path

from . import calibration as C
from . import fixtures as F
from .capture import iter_images, load_image

T = "table"
LD = "ladder"


def _cards(spec: str) -> list:
    out = []
    for tok in spec.split(","):
        fam, _, rng = tok.rpartition(":")
        a, _, b = rng.partition("-")
        out += [(fam or T, i) for i in range(int(a), int(b or a) + 1)]
    return out


PILOT0 = [
    {"block": "A baseline", "folder": "dist-40_yaw-0_light-room_lock-on_mount-tripod", "cards": "0-5,ladder:0-2",
     "how": "Tripod, phone square to the screen, 40 cm from screen to lens. Tap and hold the middle of the card "
            "until AE/AF LOCK appears."},
    {"block": "B distance 70", "folder": "dist-70_yaw-0_light-room_lock-on_mount-tripod", "cards": "0-2,ladder:0",
     "how": "As A, 70 cm."},
    {"block": "B distance 110", "folder": "dist-110_yaw-0_light-room_lock-on_mount-tripod", "cards": "0-2,ladder:0",
     "how": "As A, 110 cm."},
    {"block": "C angle 30", "folder": "dist-40_yaw-30_light-room_lock-on_mount-tripod", "cards": "0-2,ladder:1",
     "how": "As A, but move the phone sideways so it looks at the screen at about 30 degrees, lens still 40 cm "
            "from the middle of the screen."},
    {"block": "C angle 45", "folder": "dist-40_yaw-45_light-room_lock-on_mount-tripod", "cards": "0-2,ladder:1",
     "how": "As C, about 45 degrees."},
    {"block": "D glare", "folder": "dist-40_yaw-0_light-glare_lock-on_mount-tripod", "cards": "3-5",
     "how": "As A, with a desk lamp placed so its reflection crosses part of the card.",
     "skip": "dropped 2026-12-03: the target rig is a front-facing tripod in a room without screen reflections"},
    {"block": "E handheld", "folder": "dist-40_yaw-0_light-room_lock-off_mount-hand", "cards": "3-5,ladder:2",
     "how": "Hold the phone, no lock. Tap the card once to focus and shoot, like a normal photo.",
     "skip": "dropped 2026-12-03: the target rig is always on a tripod"},
]
VIDEO_HINT = ("Video: set up as block A (tripod, square on, 40 cm), start "
              "`ocrbench display --ids \"0-5,ladder:0-2\" --seconds 4`, lock AE/AF on the card, then record "
              "4K at 30 fps with HDR Video off (Settings > Camera > Record Video) until the last card has gone "
              "(about 40 s). Save it in the `videos` folder.")


def _ids_arg(cards: list) -> str:
    parts, by_fam = [], {}
    for fam, i in cards:
        by_fam.setdefault(fam, []).append(i)
    for fam, ids in by_fam.items():
        rng = f"{min(ids)}-{max(ids)}" if len(ids) > 1 else str(ids[0])
        parts.append(rng if fam == T else f"{fam}:{rng}")
    return ",".join(parts)


def _card_name(fam: str, i: int) -> str:
    return f"table {i}" if fam == T else f"ladder {i}"


def setup_session(root: Path, session_id: str = "A-pilot-0", plan: list = PILOT0) -> Path:
    """Create sessions/<id>/photos/<block folders>, videos/, fixtures/, session.json and SHOTLIST.md."""
    from .display import export_fixtures
    sdir = Path(root) / session_id
    photos = sdir / "photos"
    plan = [b for b in plan if not b.get("skip")]
    for b in plan:
        (photos / b["folder"]).mkdir(parents=True, exist_ok=True)
    (photos / "videos").mkdir(parents=True, exist_ok=True)
    all_cards = sorted({c for b in plan for c in _cards(b["cards"])}, key=lambda c: (c[0] != T, c[1]))
    export_fixtures(all_cards, sdir / "fixtures")
    meta_path = sdir / "session.json"
    if not meta_path.exists():
        meta_path.write_text(json.dumps({
            "session_id": session_id, "date": _dt.date.today().isoformat(), "source": "controlled-fixture",
            "camera_model": "iPhone (model and iOS version: tell Claude, or edit here)",
            "capture_mode": "native-camera-app", "lens": "1x main", "format": "HEIC photos, HEVC video",
            "display_device": "Mac built-in display (or the monitor used)", "display_resolution": "as set in System Settings",
            "display_brightness_pct": 100, "refresh_hz": 60, "ambient_lighting": "room lights on",
            "mount": "tripod", "ae_af_locked": True,
            "notes": "",
        }, indent=2))
    lines = [f"# {session_id} shot list", "",
             "One terminal command per block shows that block's cards full screen. Press any key for the next "
             "card; press q to stop. Take one photo per card, keeping all four black corner squares inside the photo.",
             "Before you start: True Tone and Night Shift off, brightness 75-100%. Camera app: Photo mode, 1x, "
             "Live Photo off, flash off.", ""]
    total = 0
    for b in plan:
        cards = _cards(b["cards"])
        total += len(cards)
        lines += [f"## {b['block']} ({len(cards)} photos)", "",
                  f"- Save photos in: `photos/{b['folder']}/`",
                  f"- Setup: {b['how']}",
                  f"- Cards: {', '.join(_card_name(*c) for c in cards)}",
                  f"- Show them: `ocrbench display --ids \"{_ids_arg(cards)}\" --manual`", ""]
    lines += [f"Total: {total} photos.", "", VIDEO_HINT, "",
              "Also take one photo of the whole setup (phone and screen) and save it in `photos/` as `rig`.", "",
              "When done: `ocrbench pilot-check` tells you whether anything is missing."]
    (sdir / "SHOTLIST.md").write_text("\n".join(lines) + "\n")
    return sdir


def _identify(path: Path) -> dict:
    try:
        img = load_image(path)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": f"cannot open ({e})", "markers": 0}
    cal = C.calibrate(img)
    if not cal.ok:
        return {"ok": False, "markers": cal.n_markers, "family": cal.family}
    import cv2
    fid = F.decode_id_from_canonical(cv2.cvtColor(C.warp_to_canonical(img, cal.H), cv2.COLOR_BGR2GRAY))
    return {"ok": fid is not None, "markers": cal.n_markers, "family": cal.family, "fid": fid,
            "camera_px_per_card_px": cal.metrics.get("px_per_canvas_px")}


def check_session(root: Path, session_id: str = "A-pilot-0", plan: list = PILOT0) -> dict:
    """Per block: photo count vs expected, cards identified, cards missing, photos not identified."""
    photos = Path(root) / session_id / "photos"
    report = {"session": session_id, "blocks": [], "problems": 0, "warnings": 0}
    known = {b["folder"] for b in plan} | {"videos"}
    for b in plan:
        if b.get("skip"):
            report["blocks"].append({"block": b["block"], "folder": b["folder"], "skipped": b["skip"]})
            continue
        exp = Counter(_cards(b["cards"]))
        folder = photos / b["folder"]
        imgs = list(iter_images(folder)) if folder.exists() else []
        got, unread = Counter(), []
        for p in imgs:
            r = _identify(p)
            if r["ok"]:
                got[(r["family"], r["fid"])] += 1
            else:
                unread.append({"file": p.name, **r})
        missing = exp - got
        extra = got - exp
        entry = {"block": b["block"], "folder": b["folder"], "photos": len(imgs), "expected": sum(exp.values()),
                 "identified": sum(got.values()), "missing_cards": [_card_name(*c) for c in missing.elements()],
                 "extra_cards": [_card_name(*c) for c in extra.elements()], "not_identified": unread}
        # 1-3 of 4 corner markers found almost always means the card was cut off or covered: retake.
        # 0 found (very blurry or card missed) and 4 found but unreadable id are kept as data.
        for u in unread:
            u["retake"] = 0 < u.get("markers", 0) < 4
        problem = (len(imgs) < sum(exp.values())
                   or (missing and len(unread) < sum(missing.values()))
                   or any(u["retake"] for u in unread))
        entry["problem"] = bool(problem)
        report["problems"] += bool(problem)
        if unread or extra:
            report["warnings"] += 1
        report["blocks"].append(entry)
    vids = [p for p in (photos / "videos").glob("*") if p.suffix.lower() in (".mov", ".mp4", ".m4v")] \
        if (photos / "videos").exists() else []
    report["videos"] = [p.name for p in vids]
    if not vids:
        report["problems"] += 1
    report["unknown_folders"] = sorted(p.name for p in photos.iterdir() if p.is_dir() and p.name not in known) \
        if photos.exists() else []
    report["ready"] = report["problems"] == 0
    return report


def render_check(rep: dict) -> str:
    out = [f"Pilot check for {rep['session']}", ""]
    for b in rep["blocks"]:
        if b.get("skipped"):
            out.append(f"[skip] {b['block']}: {b['skipped']}")
            continue
        status = "CHECK" if b.get("problem") else "ok"
        out.append(f"[{status}] {b['block']}: {b['photos']}/{b['expected']} photos, {b['identified']} cards identified")
        if b["missing_cards"]:
            out.append(f"      missing: {', '.join(b['missing_cards'])}")
        if b["extra_cards"]:
            out.append(f"      not expected here: {', '.join(b['extra_cards'])} (wrong folder or wrong card shown?)")
        for u in b["not_identified"]:
            why = u.get("error") or f"{u['markers']}/4 corner markers found"
            todo = ("RETAKE: a corner of the card is probably cut off or covered" if u.get("retake") else
                    "keep it if the card is in the photo (blurry or glary photos are data); retake if it missed the card")
            out.append(f"      {u['file']}: card not identified ({why}). {todo}")
    out.append(f"[{'ok' if rep['videos'] else 'CHECK'}] video: {', '.join(rep['videos']) or 'none found in photos/videos/'}")
    if rep["unknown_folders"]:
        out.append(f"note: folders not in the shot list (ignored): {', '.join(rep['unknown_folders'])}")
    out += [""]
    out.append("READY TO SEND." if rep["ready"] else "Not ready yet: fix the CHECK lines above, then run this again.")
    return "\n".join(out)


PILOT_EVAL_ENGINES = ("tesseract", "tesseract+wl", "rapidocr-rec", "applevision")


def select_engines(engines: str = "auto") -> list | None:
    """'auto': every Pilot engine that is available here. Otherwise a comma list, all of which must be
    available. Prints what it skips or why it fails; returns None on failure."""
    from .ocr import ENGINES, get_engine
    if engines == "auto":
        names, skipped = [], []
        for n in PILOT_EVAL_ENGINES:
            if n not in ENGINES:
                continue
            ok, msg = ENGINES[n]().available()
            (names if ok else skipped).append(n if ok else (n, msg))
        for n, msg in skipped:
            print(f"Skipping {n}: {msg}")
    else:
        names = [e.strip() for e in engines.split(",") if e.strip()]
        unknown = [n for n in names if n not in ENGINES]
        if unknown:
            print(f"Unknown engine(s): {', '.join(unknown)}. Known: {', '.join(ENGINES)}")
            return None
        bad = [(n, get_engine(n).available()) for n in names]
        bad = [(n, a[1]) for n, a in bad if not a[0]]
        if bad:
            for n, msg in bad:
                print(f"Engine {n} is not available: {msg}")
            return None
    if not names:
        print("No engine is available. Run `ocrbench doctor`.")
        return None
    return names


def pilot_eval(session: str, root, dataset, results, engines: str = "auto", force: bool = False) -> int:
    """Ingest a shot session once, run every available engine on it, write runs, reports and a comparison."""
    import json
    from . import dataset as DS
    from . import samples as S
    from .pipeline import PipelineConfig, run
    from .report import compare_v1, render_v1

    root, dataset, results = Path(root), Path(dataset), Path(results)
    sdir = root / session
    ds_session = dataset / "physical" / session
    if ds_session.exists():
        print(f"Reusing ingested session {ds_session} (sessions are immutable, not re-ingested).")
    else:
        meta_path, photos = sdir / "session.json", sdir / "photos"
        if not meta_path.exists() or not photos.exists():
            print(f"Cannot find {meta_path} and {photos}. Run pilot-setup first, and put the photos in the block folders.")
            return 2
        DS.ingest(photos, dataset / "physical", json.loads(meta_path.read_text()))
        print(f"Ingested {photos} into {ds_session}.")
    DS.assign_split(dataset, session, "train")
    val = DS.validate_dataset(dataset)
    if not val["ok"]:
        print("Dataset validation reported errors, stopping:")
        for e in val["errors"]:
            print(f"  - {e}")
        return 1

    names = select_engines(engines)
    if names is None:
        return 2

    outs = {n: results / "runs" / f"{session.lower()}_{n.replace('+', '-')}" for n in names}
    exist = [str(o) for o in outs.values() if o.exists()]
    if exist and not force:
        print("Run directories already exist (use --force to overwrite):\n  " + "\n  ".join(exist))
        return 1
    if force:
        import shutil
        for o in outs.values():
            shutil.rmtree(o, ignore_errors=True)

    samples = S.physical(ds_session, dataset, skip_top_level=True)
    print(f"{len(samples)} photos to evaluate (the rig photo and other top-level images are skipped).")
    runs = []
    for n in names:
        print(f"Running {n} ...")
        r = run(samples, PipelineConfig(engine=n, modes=("pipeline", "reference")), outs[n])
        (outs[n] / "REPORT.md").write_text(render_v1(r) + "\n")
        runs.append(r)
    results.mkdir(parents=True, exist_ok=True)
    cmp_path = results / f"{session.upper()}_COMPARE.md"
    text = compare_v1(runs)
    cmp_path.write_text(text + "\n")
    print(text)
    print("\nOutput:")
    for n in names:
        print(f"  {outs[n]}/REPORT.md")
    print(f"  {cmp_path}")
    return 0
