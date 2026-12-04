"""Copy a run keeping only some fixtures (e.g. cards never used for training), so metrics.py scores just those.

    python scripts/subset_run.py <run_dir> <out_dir> --keep "table:3-5,ladder:1-2"
"""
import argparse
import json
import shutil
from pathlib import Path

from train_crnn_poc import parse_cards

ap = argparse.ArgumentParser()
ap.add_argument("run")
ap.add_argument("out")
ap.add_argument("--keep", required=True)
a = ap.parse_args()
keep = parse_cards(a.keep)
src, dst = Path(a.run), Path(a.out)
dst.mkdir(parents=True, exist_ok=True)
shutil.copy(src / "manifest.json", dst / "manifest.json")
for name in ("frames.jsonl", "predictions.jsonl"):
    with open(src / name) as f, open(dst / name, "w") as g:
        for line in f:
            r = json.loads(line)
            if (r.get("family"), r.get("fixture_id")) in keep:
                g.write(line)
m = json.loads((dst / "manifest.json").read_text())
m["subset"] = {"from": str(src), "keep": a.keep}
(dst / "manifest.json").write_text(json.dumps(m, indent=1))
print(dst)
