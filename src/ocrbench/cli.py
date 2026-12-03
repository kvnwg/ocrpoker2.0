"""ocrbench command line."""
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


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ocrbench")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("devices", help="probe attached cameras / UVC capture devices")

    p = sub.add_parser("export-fixtures", help="write fixture PNGs + ground-truth manifest")
    p.add_argument("--ids", default="0-9")
    p.add_argument("--out", default=str(REPO / "fixtures_out"))

    p = sub.add_parser("display", help="show fixtures on screen for physical capture")
    p.add_argument("--ids", default="0-9")
    p.add_argument("--seconds", type=float, default=3.0)
    p.add_argument("--manual", action="store_true", help="advance on keypress (q/Esc quits)")
    p.add_argument("--screen", default="1920x1080")
    p.add_argument("--scale", type=float, default=1.0)
    p.add_argument("--windowed", action="store_true")
    p.add_argument("--log", default=str(REPO / "sessions" / "display_log.jsonl"))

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

    p = sub.add_parser("sim-benchmark", help="SIMULATED stress sweeps (not physical accuracy)")
    p.add_argument("--engine", required=True)
    p.add_argument("--preproc", default="basic")
    p.add_argument("--split", choices=["dev", "heldout"], default="dev")
    p.add_argument("--n", type=int, default=12)
    p.add_argument("--axes", default="all", help="comma list of sweep axes or 'all'")
    p.add_argument("--out", required=True)

    p = sub.add_parser("eval-session", help="evaluate one recorded physical session")
    p.add_argument("--engine", required=True)
    p.add_argument("--preproc", default="basic")
    p.add_argument("--session", required=True)
    p.add_argument("--dataset", default=str(REPO / "datasets"))
    p.add_argument("--out", required=True)

    p = sub.add_parser("report", help="markdown report(s) from run dirs")
    p.add_argument("runs", nargs="+")
    p.add_argument("--compare", action="store_true")

    a = ap.parse_args(argv)

    if a.cmd == "devices":
        from .capture import list_devices
        print(json.dumps(list_devices(), indent=1))
    elif a.cmd == "export-fixtures":
        from .display import export_fixtures
        print(export_fixtures(_ids(a.ids), Path(a.out)))
    elif a.cmd == "display":
        from .display import run_display
        w, h = (int(x) for x in a.screen.split("x"))
        run_display(_ids(a.ids), a.seconds, (w, h), a.scale, Path(a.log), fullscreen=not a.windowed, manual=a.manual)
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
    elif a.cmd == "report":
        from .report import compare, load_summary, run_report
        sums = [(Path(r).name, load_summary(Path(r))) for r in a.runs]
        print(compare(sums) if a.compare else "\n\n".join(run_report(s, n) for n, s in sums))
    return 0


if __name__ == "__main__":
    sys.exit(main())
