"""Full-scale M2 acceptance: v1 pipeline predictions vs the frozen v0 goldens (same environment)."""
import sys
from pathlib import Path

from ocrbench.store import _read_jsonl, load_run

R = Path(__file__).resolve().parents[1] / "results" / "runs"
PAIRS = (("v1_sim_dev_tesseract-wl", "dev_tesseract_basic"), ("v1_sim_dev_rapidocr-rec", "dev_rapidocrrec_basic"))
bad = 0
for v1, gold in PAIRS:
    if not (R / v1 / "manifest.json").exists():
        print(f"{v1}: missing")
        bad += 1
        continue
    g = {(r["cond"], r["fid"], r["field"]): (r["pred"], r["conf"], r["stage"]) for r in _read_jsonl(R / gold / "fields.jsonl")}
    rows = [p for p in load_run(R / v1).preds if p["mode"] == "pipeline"]
    mism = [p for p in rows if (p["pred"], round(p["conf"], 4), p["stage"]) != g.get((p["condition"], p["fixture_id"], p["field"]))]
    print(f"{v1} vs {gold}: {len(rows)} rows compared, {len(g)} golden rows, {len(mism)} differences")
    bad += len(mism) + (len(rows) != len(g))
sys.exit(1 if bad else 0)
