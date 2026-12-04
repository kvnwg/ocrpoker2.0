"""Contrast-filter sweep (E016): run each enhance option x engine on one physical sample set, then
report exact match per run from metrics.py (paired by fixture against `basic`).

Training-split exploration only: a filter becomes the default only if it also wins on held-out data.

  python scripts/enhance_sweep.py --video sessions/A-pilot-0/photos/videos/IMG_2334.MOV --decode hlg-sdr
  python scripts/enhance_sweep.py --session datasets/physical/A-pilot-0     # photos (after pilot-eval)
"""
import argparse
import os

os.environ.setdefault("OMP_THREAD_LIMIT", "1")   # one Tesseract thread per call; the sweep runs workers in parallel
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from ocrbench.metrics import paired_runs
from ocrbench.store import load_run

ENH = ("none", "basic", "stretch", "clahe", "otsu")


def _samples(a):
    if a.video:
        from ocrbench import video as V
        return V.video_samples(Path(a.video), Path(a.frames_root), a.session_id, a.setup, decode=a.decode)[0]
    from ocrbench import samples as S
    return S.physical(Path(a.session), Path(a.session).parents[1], skip_top_level=True)


def _one(job):
    a, eng, enh, out = job
    from ocrbench.pipeline import PipelineConfig, run
    run(_samples(a), PipelineConfig(engine=eng, enhance=enh, modes=("pipeline",)), out)
    return str(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video")
    ap.add_argument("--decode", default="opencv")
    ap.add_argument("--frames-root", default="sessions/A-pilot-0/video_frames")
    ap.add_argument("--setup", default="dist-40_yaw-0_light-room_lock-on_mount-tripod")
    ap.add_argument("--session-id", default="A-pilot-0")
    ap.add_argument("--session")
    ap.add_argument("--engines", default="tesseract,rapidocr-rec")
    ap.add_argument("--out", default="results/runs/sweep")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    tag = f"video-{a.decode}" if a.video else "photo"
    _samples(a)   # extract frames once before the workers start
    jobs = [(a, e, x, Path(a.out) / f"{tag}_{e.replace('+', '-')}_{x}") for e in a.engines.split(",") for x in ENH]
    todo = [j for j in jobs if not (j[3] / "manifest.json").exists()]
    with ProcessPoolExecutor(a.workers) as ex:
        list(ex.map(_one, todo))
    lines = [f"# Contrast-filter sweep: {tag} (training split, exploration)", "",
             "Exact match, full pipeline, 95% fixture-cluster bootstrap; difference vs `basic` paired by fixture.", "",
             "| engine | filter | table exact | ladder exact | all exact | all minus basic, points |", "|---|---|---|---|---|---|"]
    for e in a.engines.split(","):
        base = load_run(jobs[[j[1:3] for j in jobs].index((e, "basic"))][3])
        for x in ENH:
            r = load_run(Path(a.out) / f"{tag}_{e.replace('+', '-')}_{x}")
            res = paired_runs(r, base, n_boot=2000)

            def cell(p):
                if not p.get("n_fixtures"):
                    return "n/a"
                lo, hi = p["a"]["ci"]["exact_match"]
                return f"{100 * p['a']['exact_match']:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]"
            d = res["all"]["diff"]["exact_match"]
            dd = "0" if x == "basic" else f"{100 * d['diff']:+.1f} [{100 * d['ci'][0]:+.1f}, {100 * d['ci'][1]:+.1f}]"
            lines.append(f"| {e} | {x} | {cell(res['table'])} | {cell(res['ladder'])} | {cell(res['all'])} | {dd} |")
    out = Path("results") / f"A-PILOT-0_SWEEP_{tag.upper()}.md"
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
