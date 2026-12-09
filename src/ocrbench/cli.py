"""ocrbench command line.

v1 (ADR-001): bench, eval-physical, metrics, report, calib-compare, redecode.
Inference commands only write runs; every number comes from `metrics`/`report` over stored
predictions. Legacy v0 runner: sim-benchmark, eval-session (kept to regenerate the v0 goldens).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _ids(spec: str) -> list[int]:
    out: list[int] = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def _items(spec: str, default_family: str = "table") -> list:
    """'0-5,ladder:0-2' -> [('table',0)..('table',5),('ladder',0)..('ladder',2)]"""
    out = []
    for tok in spec.split(","):
        fam, _, rng = tok.rpartition(":")
        out += [(fam or default_family, i) for i in _ids(rng)]
    return out


def _route(spec: str) -> tuple:
    if not spec:
        return ()
    return tuple(tuple(kv.split("=", 1)) for kv in spec.split(","))


def _policy(a, manifest):
    from .metrics import Policy
    over = {}
    if a.reject_thr is not None:
        over["reject_thr"] = a.reject_thr
    if a.conf_thr is not None:
        over["conf_thr"] = a.conf_thr
    if a.reject_invalid:
        over["reject_invalid"] = True
    return Policy.from_manifest(manifest, **over)


def _add_policy_args(p):
    p.add_argument("--cluster", choices=["fixture", "frame", "session"], default="fixture")
    p.add_argument("--reject-thr", type=float)
    p.add_argument("--conf-thr", type=float)
    p.add_argument("--reject-invalid", action="store_true", help="also reject grammar-invalid reads")
    p.add_argument("--n-boot", type=int, default=2000)


def _add_pipeline_args(p, modes_default):
    p.add_argument("--engine", required=True, help="tesseract, tesseract+wl, rapidocr, rapidocr-rec, paddleocr, applevision")
    p.add_argument("--route", default="", help="per-kind overrides, e.g. amount=rapidocr-rec,rank=tesseract+wl")
    p.add_argument("--enhance", default="basic", help="none, basic, otsu, clahe")
    p.add_argument("--grammar", default="fixture-v1")
    p.add_argument("--modes", default=modes_default)


def _doctor() -> int:
    """Installation check, including one read per available engine on a clean generated card."""
    import platform

    import cv2
    import numpy

    from . import fixtures as F
    from . import layout as L
    from .capture import HEIC
    from .ocr import ENGINES, PREPROCESSORS, get_engine, normalize
    print(f"python {platform.python_version()} on {platform.platform()} ({platform.machine()})")
    print(f"opencv {cv2.__version__}, numpy {numpy.__version__}, iPhone HEIC photos: "
          f"{'yes' if HEIC else 'NO (pip install pillow-heif)'}")
    region = next(r for r in L.SCORED_REGIONS if r.name == "pot")
    crop = F.render(0)[region.y:region.y + region.h, region.x:region.x + region.w]
    truth = F.ground_truth(0)["pot"]
    usable = 0
    for name in ENGINES:
        e = get_engine(name)
        ok, msg = e.available()
        if not ok:
            print(f"  {name:13s} not installed ({msg})")
            continue
        try:
            e.load()
            text, conf = e.recognize(PREPROCESSORS["basic"](crop), "amount")
            read = normalize("amount", text)
            print(f"  {name:13s} ok, version {e.version()}: read {read!r} (truth {truth!r}, confidence {conf:.2f})")
            usable += 1
        except Exception as ex:  # noqa: BLE001
            print(f"  {name:13s} installed but failed: {ex!r}")
    print("Ready." if HEIC and usable else "Something is missing: see the lines above.")
    return 0 if HEIC and usable else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ocrbench")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("devices", help="probe attached cameras / UVC capture devices")
    sub.add_parser("doctor", help="check the install: libraries, HEIC, OCR engines, one test read per engine")

    p = sub.add_parser("pilot-setup", help="create the Pilot-0 session folders, shot list and session.json")
    p.add_argument("--session", default="A-pilot-0")
    p.add_argument("--root", default=str(REPO / "sessions"))

    p = sub.add_parser("pilot-check", help="check Pilot-0 photos before sending (no OCR)")
    p.add_argument("--session", default="A-pilot-0")
    p.add_argument("--root", default=str(REPO / "sessions"))

    p = sub.add_parser("pilot-eval", help="ingest a shot session once and evaluate every available engine on it")
    p.add_argument("--session", default="A-pilot-0")
    p.add_argument("--root", default=str(REPO / "sessions"))
    p.add_argument("--dataset", default=str(REPO / "datasets"))
    p.add_argument("--results", default=str(REPO / "results"))
    p.add_argument("--engines", default="auto", help="auto or a comma list, e.g. tesseract,applevision")
    p.add_argument("--force", action="store_true", help="overwrite existing run directories")

    p = sub.add_parser("video-eval", help="evaluate a session's fixture videos: k steady frames per card, paired with photos")
    p.add_argument("--session", default="A-pilot-0")
    p.add_argument("--root", default=str(REPO / "sessions"))
    p.add_argument("--results", default=str(REPO / "results"))
    p.add_argument("--video", action="append", help="video file (default: every video in photos/videos/)")
    p.add_argument("--setup", default=None, help="setup folder the video matches (default: block A)")
    p.add_argument("--engines", default="auto")
    p.add_argument("--per-card", type=int, default=5)
    p.add_argument("--route", default="", help="per-kind engine overrides, e.g. rank=rank-template")
    p.add_argument("--middle", type=float, default=0.5, help="central share of each card window to sample from")
    p.add_argument("--decode", default="default", choices=("default", "opencv", "hlg-sdr"),
                   help="opencv (default): 8-bit decode, no HDR handling; hlg-sdr: ffmpeg 16-bit decode with "
                        "HDR (HLG) to SDR conversion, a named variant")
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("pair-compare", help="paired-by-fixture comparison of two stored runs (no inference)")
    p.add_argument("run_a")
    p.add_argument("run_b")
    p.add_argument("--cond-a")
    p.add_argument("--cond-b")
    p.add_argument("--mode", default="pipeline")
    p.add_argument("--out")

    p = sub.add_parser("export-fixtures", help="write fixture PNGs + ground-truth manifest")
    p.add_argument("--ids", default="0-9", help="e.g. '0-5' or '0-5,ladder:0-2'")
    p.add_argument("--family", default="table")
    p.add_argument("--out", default=str(REPO / "fixtures_out"))

    p = sub.add_parser("display", help="show fixtures on screen for physical capture")
    p.add_argument("--ids", default="0-9", help="e.g. '0-5' or '0-5,ladder:0-2'")
    p.add_argument("--family", default="table")
    p.add_argument("--seconds", type=float, default=3.0)
    p.add_argument("--manual", action="store_true", help="advance on keypress (q/Esc quits)")
    p.add_argument("--screen", default="1920x1080")
    p.add_argument("--scale", type=float, default=1.0)
    p.add_argument("--windowed", action="store_true")
    p.add_argument("--log", default=str(REPO / "sessions" / "display_log.jsonl"))

    p = sub.add_parser("sync-screen", help="full-screen marker grid then black/white flashes; run at the start and end of every recording")
    p.add_argument("--screen", default="1920x1080", help="the display's resolution, e.g. 2560x1440")
    p.add_argument("--log", default=str(REPO / "sessions" / "display_log.jsonl"))

    p = sub.add_parser("align", help="align an iPhone video with a screen recording of the same screen")
    p.add_argument("--camera", required=True)
    p.add_argument("--screen", required=True)
    p.add_argument("--out", required=True, help="folder for alignment.json and check images (keep out of git)")
    p.add_argument("--checks", type=int, default=4, help="side-by-side check images")

    p = sub.add_parser("record-stills", help="record lossless stills from a live device")
    p.add_argument("--device", type=int, default=0)
    p.add_argument("--out", required=True)
    p.add_argument("--n", type=int, default=30)
    p.add_argument("--interval", type=float, default=0.5)

    p = sub.add_parser("record-video", help="record a video + timestamps from a live device")
    p.add_argument("--device", type=int, default=0)
    p.add_argument("--out", required=True)
    p.add_argument("--seconds", type=float, default=30)

    p = sub.add_parser("ingest", help="ingest a folder of photos/videos as one immutable session")
    p.add_argument("--src", required=True)
    p.add_argument("--dataset", default=str(REPO / "datasets"))
    p.add_argument("--session-json", required=True)
    p.add_argument("--split", choices=["train", "val", "heldout"])

    p = sub.add_parser("validate-dataset")
    p.add_argument("--dataset", default=str(REPO / "datasets"))

    # ---- v1 ----
    p = sub.add_parser("bench", help="v1 SIMULATED benchmark with error budget (not physical accuracy)")
    _add_pipeline_args(p, "pipeline,oracle_geometry,reference")
    p.add_argument("--family", default="table", choices=["table", "ladder"])
    p.add_argument("--split", choices=["dev", "heldout"], default="dev")
    p.add_argument("--n", type=int, default=12)
    p.add_argument("--axes", default="all", help="comma list of sweep axes or 'all' (clean always included)")
    p.add_argument("--out", required=True)

    p = sub.add_parser("eval-physical", help="v1 evaluation of an ingested controlled-fixture session")
    _add_pipeline_args(p, "pipeline,reference")
    p.add_argument("--session", required=True, help="datasets/physical/<session_id>")
    p.add_argument("--dataset", default=str(REPO / "datasets"))
    p.add_argument("--out", required=True)

    p = sub.add_parser("metrics", help="recompute metrics from a stored run (no inference) as JSON")
    p.add_argument("run")
    _add_policy_args(p)

    p = sub.add_parser("vote", help="multi-frame voting with abstention over a stored run (no inference)")
    p.add_argument("run")
    p.add_argument("--min-share", type=float, default=0.6, help="winning read must hold this share of frames")
    _add_policy_args(p)

    p = sub.add_parser("report", help="markdown report(s) from stored runs (no inference)")
    p.add_argument("runs", nargs="+")
    p.add_argument("--compare", action="store_true")
    p.add_argument("--out", help="write to this file instead of stdout")
    _add_policy_args(p)

    p = sub.add_parser("calib-compare", help="compare confidence-calibration methods on a stored run")
    p.add_argument("run")
    p.add_argument("--mode", default="pipeline")
    p.add_argument("--folds", type=int, default=4)
    p.add_argument("--target", type=float, default=0.99)
    p.add_argument("--out", help="write markdown here")

    p = sub.add_parser("lexicon-snap", help="hint variant: snap name reads to the table roster (no inference)")
    p.add_argument("run")
    p.add_argument("--out", required=True)
    p.add_argument("--max-dist", type=int, default=2)

    p = sub.add_parser("redecode", help="apply another grammar to stored raw text (no inference)")
    p.add_argument("run")
    p.add_argument("--grammar", required=True)
    p.add_argument("--out", required=True)

    # ---- legacy v0 ----
    p = sub.add_parser("sim-benchmark", help="LEGACY v0 runner (regenerates v0 goldens)")
    p.add_argument("--engine", required=True)
    p.add_argument("--preproc", default="basic")
    p.add_argument("--split", choices=["dev", "heldout"], default="dev")
    p.add_argument("--n", type=int, default=12)
    p.add_argument("--axes", default="all")
    p.add_argument("--out", required=True)

    p = sub.add_parser("eval-session", help="LEGACY v0 physical session evaluation (Testing Hub annotations)")
    p.add_argument("--engine", required=True)
    p.add_argument("--preproc", default="basic")
    p.add_argument("--session", required=True)
    p.add_argument("--dataset", default=str(REPO / "datasets"))
    p.add_argument("--out", required=True)

    a = ap.parse_args(argv)

    if a.cmd == "doctor":
        return _doctor()
    if a.cmd == "pilot-setup":
        from .pilot import setup_session
        sdir = setup_session(Path(a.root), a.session)
        print((sdir / "SHOTLIST.md").read_text())
        print(f"Folders created under {sdir / 'photos'}. The shot list above is also saved in {sdir / 'SHOTLIST.md'}.")
        return 0
    if a.cmd == "pilot-check":
        from .pilot import check_session, render_check
        rep = check_session(Path(a.root), a.session)
        print(render_check(rep))
        return 0 if rep["ready"] else 1
    if a.cmd == "pilot-eval":
        from .pilot import pilot_eval
        return pilot_eval(a.session, a.root, a.dataset, a.results, a.engines, a.force)
    if a.cmd == "video-eval":
        from .video import video_eval
        return video_eval(a.session, a.root, a.results, a.video, a.setup, a.engines, a.per_card, a.middle, a.force, a.decode,
                          _route(a.route))
    if a.cmd == "pair-compare":
        from .metrics import paired_runs
        from .report import render_paired
        from .store import load_run
        ra, rb = load_run(Path(a.run_a)), load_run(Path(a.run_b))
        text = render_paired(paired_runs(ra, rb, a.cond_a, a.cond_b, a.mode), ra.label, rb.label)
        if a.out:
            Path(a.out).write_text(text + "\n")
            print(a.out)
        else:
            print(text)
        return 0
    if a.cmd == "devices":
        from .capture import list_devices
        print(json.dumps(list_devices(), indent=1))
    elif a.cmd == "export-fixtures":
        from .display import export_fixtures
        print(export_fixtures(_items(a.ids, a.family), Path(a.out)))
    elif a.cmd == "display":
        from .display import run_display
        w, h = (int(x) for x in a.screen.split("x"))
        run_display(_items(a.ids, a.family), a.seconds, (w, h), a.scale, Path(a.log),
                    fullscreen=not a.windowed, manual=a.manual)
    elif a.cmd == "sync-screen":
        from .align import run_sync_screen
        w, h = (int(x) for x in a.screen.split("x"))
        run_sync_screen((w, h), Path(a.log))
    elif a.cmd == "align":
        import cv2
        import numpy as np
        from .align import align, camera_to_screen, frame_at
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        al = align(a.camera, a.screen)
        (out / "alignment.json").write_text(al.to_json())
        print(f"time: camera = {al.time['a']:.6f} x screen + {al.time['b']:.3f} s "
              f"(max edge residual {al.time['resid_ms_max']:.0f} ms)")
        print(f"space: {al.start['n_markers']} grid markers, rms {al.start['rms_px']:.2f} screen px; "
              f"start vs end drift {al.drift_px if al.drift_px is None else round(al.drift_px, 2)} px")
        for n in al.notes:
            print("  note:", n)
        cap = cv2.VideoCapture(a.screen)
        dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / max(cap.get(cv2.CAP_PROP_FPS), 1e-6)
        cap.release()
        for k in range(a.checks):
            t = dur * (k + 1) / (a.checks + 1)
            scr, cam = frame_at(a.screen, t), frame_at(a.camera, al.camera_time(t))
            if scr is None or cam is None:
                continue
            cv2.imwrite(str(out / f"check_{k}.jpg"), np.hstack([camera_to_screen(cam, al), scr]))
        print(f"wrote {out / 'alignment.json'} and check images (left: camera warped to screen, right: screen)")
    elif a.cmd == "record-stills":
        from .capture import record_stills
        print(record_stills(a.device, Path(a.out), a.n, a.interval))
    elif a.cmd == "record-video":
        from .capture import record_video
        print(record_video(a.device, Path(a.out), a.seconds))
    elif a.cmd == "ingest":
        from .dataset import assign_split, ingest
        meta = json.loads(Path(a.session_json).read_text())
        sdir = ingest(Path(a.src), Path(a.dataset) / "physical", meta)
        if a.split:
            assign_split(Path(a.dataset), meta["session_id"], a.split)
        print(sdir)
    elif a.cmd == "validate-dataset":
        from .dataset import validate_dataset
        r = validate_dataset(Path(a.dataset))
        print(json.dumps(r, indent=1))
        return 0 if r["ok"] else 1
    elif a.cmd == "bench":
        from . import degrade as D
        from . import layout as L
        from . import samples as S
        from .pipeline import PipelineConfig, run
        lo, _ = L.DEV_ID_RANGE if a.split == "dev" else L.HELDOUT_ID_RANGE
        conds = D.all_conditions()
        if a.axes != "all":
            keep = set(a.axes.split(","))
            conds = [(ax, c) for ax, c in conds if ax in keep or ax == "clean"]
        cfg = PipelineConfig(engine=a.engine, route=_route(a.route), enhance=a.enhance, grammar=a.grammar,
                             modes=tuple(a.modes.split(",")))
        r = run(S.simulated(list(range(lo, lo + a.n)), conds, a.family), cfg, Path(a.out), progress=True)
        print(r.path)
    elif a.cmd == "eval-physical":
        from . import samples as S
        from .pipeline import PipelineConfig, run
        cfg = PipelineConfig(engine=a.engine, route=_route(a.route), enhance=a.enhance, grammar=a.grammar,
                             modes=tuple(a.modes.split(",")))
        r = run(S.physical(Path(a.session), Path(a.dataset)), cfg, Path(a.out), progress=True)
        print(r.path)
    elif a.cmd == "metrics":
        from .metrics import run_summary
        from .store import load_run
        run_ = load_run(Path(a.run))
        print(json.dumps(run_summary(run_, _policy(a, run_.manifest), a.cluster, a.n_boot), indent=1, default=float))
    elif a.cmd == "vote":
        from .metrics import vote_summary
        from .store import load_run
        run_ = load_run(Path(a.run))
        print(json.dumps(vote_summary(run_, _policy(a, run_.manifest), a.min_share, a.cluster, a.n_boot),
                         indent=1, default=float))
    elif a.cmd == "report":
        from .report import compare_v1, render_v1
        from .store import load_run
        runs = [load_run(Path(r)) for r in a.runs]
        text = compare_v1(runs, a.cluster, a.n_boot) if a.compare else \
            "\n\n".join(render_v1(r, _policy(a, r.manifest), a.cluster, a.n_boot) for r in runs)
        if a.out:
            Path(a.out).write_text(text + "\n")
            print(a.out)
        else:
            print(text)
    elif a.cmd == "calib-compare":
        from .calib_methods import compare_run, render
        from .store import load_run
        res = compare_run(load_run(Path(a.run)), a.mode, a.folds, a.target)
        text = render(res)
        if a.out:
            Path(a.out).write_text(text + "\n")
            print(a.out)
        else:
            print(text)
    elif a.cmd == "lexicon-snap":
        from .store import lexicon_snap, load_run
        print(lexicon_snap(load_run(Path(a.run)), Path(a.out), a.max_dist))
    elif a.cmd == "redecode":
        from .store import load_run, redecode
        print(redecode(load_run(Path(a.run)), a.grammar, Path(a.out)))
    elif a.cmd == "sim-benchmark":
        from . import degrade as D
        from . import layout as L
        from .evaluate import EvalParams, run_sim_benchmark
        from .report import run_report
        lo, hi = L.DEV_ID_RANGE if a.split == "dev" else L.HELDOUT_ID_RANGE
        fids = list(range(lo, lo + a.n))
        conds = D.all_conditions()
        if a.axes != "all":
            keep = set(a.axes.split(","))
            conds = [(ax, c) for ax, c in conds if ax in keep or ax == "clean"]
        out = Path(a.out)
        s = run_sim_benchmark(a.engine, fids, conds, EvalParams(preproc=a.preproc), out, REPO / "results")
        (out / "REPORT.md").write_text(run_report(s, f"SIMULATED benchmark: {a.engine}/{a.preproc}/{a.split}"))
        print(out / "REPORT.md")
    elif a.cmd == "eval-session":
        from .evaluate import EvalParams
        from .report import run_report
        from .session_eval import run_session_eval
        out = Path(a.out)
        s = run_session_eval(a.engine, Path(a.session), EvalParams(preproc=a.preproc), out, Path(a.dataset))
        (out / "REPORT.md").write_text(run_report(s, f"Physical session: {a.session}"))
        print(out / "REPORT.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
