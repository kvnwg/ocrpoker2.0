"""Per-photo breakdown of a pilot-eval run: table fields read exactly, ladder hits per em size, geometry.

Exploratory helper (prints observations, no reported metrics; those come from metrics.py).
Usage: python scripts/pilot_breakdown.py results/runs/a-pilot-0_tesseract [condition-substring] [--misses]
"""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ocrbench import layout, store  # noqa: E402


def main(argv):
    run_dir = argv[0]
    want = next((a for a in argv[1:] if not a.startswith("--")), None)
    misses = "--misses" in argv
    run = store.load_run(run_dir)
    frames = {f["frame_id"]: f for f in run.frames if f["mode"] == "pipeline"}
    preds = [p for p in run.preds if p["mode"] == "pipeline"]
    for fid, f in sorted(frames.items(), key=lambda kv: (kv[1].get("condition", ""), kv[0])):
        if want and want not in fid:
            continue
        g = (f.get("localize") or {}).get("geometry") or {}
        geo = (f"pxpc={g.get('px_per_canvas_px', 0):.3f} kh={g.get('keystone_h', 0):.2f} "
               f"kv={g.get('keystone_v', 0):.2f}") if g else "no geometry"
        ps = [p for p in preds if p["frame_id"] == fid]
        if f["family"] == "table":
            ok = sum(p["pred"] == p["gt"] for p in ps)
            print(f"{fid} table {f['fixture_id']} {ok}/{len(ps)} {geo}")
        else:
            by = collections.defaultdict(lambda: [0, 0])
            for p in ps:
                s = layout.ladder_size(p["field"])
                by[s][0] += p["pred"] == p["gt"]
                by[s][1] += 1
            cells = " ".join(f"{s}:{a}/{b}" for s, (a, b) in sorted(by.items()))
            print(f"{fid} ladder {f['fixture_id']} {geo}  {cells}")
        if misses:
            for p in ps:
                if p["pred"] != p["gt"]:
                    print(f"    miss {p['field']}: gt={p['gt']!r} raw={p['raw']!r} conf={p['conf']}")


if __name__ == "__main__":
    main(sys.argv[1:])
