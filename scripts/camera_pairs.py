"""Offline paired replay. From repo root with ocrbench installed: python scripts/camera_pairs.py."""
from collections import Counter
from pathlib import Path

import numpy as np

from ocrbench import metrics, store


def read(path, mode="pipeline"):
    run = store.load_run(path)
    if run.source != "physical-controlled-fixture":
        raise ValueError("Controlled fixtures only")
    frames, preds = run.select(mode)
    if not frames or any(f["stage"] != "ok" for f in frames):
        raise ValueError(f"Missing or failed frames: {path}")
    rows = metrics.score(preds, metrics.Policy(), metrics.cluster_map(frames))
    data = {(r["frame_id"], r["field"]): r for r in rows}
    if len(data) != len(rows) or not data or not all(r["scored"] for r in rows):
        raise ValueError("Expected unique scored fields")
    return data, frames


def match(a, b):
    if a.keys() != b.keys() or any((a[k]["gt"], a[k]["cluster"]) !=
                                    (b[k]["gt"], b[k]["cluster"]) for k in a):
        raise ValueError("Mismatched fields, fixtures or truth")


def compare(label, a, b):
    match(a, b)
    rows = list(b.values())
    wins = sum(r["exact"] and not a[k]["exact"] for k, r in b.items())
    losses = sum(not r["exact"] and a[k]["exact"] for k, r in b.items())
    good = sum(r["accepted"] and r["exact"] for r in rows)
    wrong = sum(r["accepted"] and not r["exact"] for r in rows)
    clusters = sorted({r["cluster"] for r in rows})
    totals = []
    for cluster in clusters:
        keys = [k for k in b if b[k]["cluster"] == cluster]
        change = sum(int(b[k]["accepted"] and b[k]["exact"]) -
                     int(a[k]["accepted"] and a[k]["exact"]) for k in keys)
        totals.append((change, len(keys)))
    totals = np.array(totals)
    draws = np.random.default_rng(20261203).integers(len(clusters), size=(2000, len(clusters)))
    delta, n = totals[draws].sum(axis=1).T
    ci = np.percentile(100 * delta / n, [2.5, 97.5])
    print(label, len(rows), sum(r["exact"] for r in rows), wins, losses, good, wrong,
          len(rows) - good - wrong, "correct output delta CI (pp)", ci.round(2))


def fallback(a, b, agree=False):
    match(a, b)
    return {k: b[k] if not r["accepted"] and b[k]["accepted"]
            and (not agree or (not r["invalid_confidence"] and r["pred"] == b[k]["pred"])) else r for k, r in a.items()}


def temporal(label, a):
    rows = list(a.values())
    baseline = metrics.vote_rows(rows)
    raw = metrics.vote_rows([dict(r, accepted=not r["invalid_confidence"] and not r["missing"])
                             for r in rows])
    support = Counter((r["cluster"], r["field"], r["pred"]) for r in rows if r["accepted"])
    if any(v["n_frames"] != 5 for v in baseline):
        raise ValueError("Expected five frames per field")
    rescued = [v for old, v in zip(baseline, raw) if old["abstain"] and not v["abstain"]
               and support[v["cluster"], v["field"], v["pred"]] >= 2]
    print(label, "voted n/correct/wrong", len(baseline), sum(v["exact"] for v in baseline),
          sum(v["silent_wrong"] for v in baseline), "added correct/wrong",
          sum(v["exact"] for v in rescued), sum(v["silent_wrong"] for v in rescued))


def photos(root):
    data, frames = read(root / "a-pilot-0_tesseract")
    for axis, levels, ladder in [("dist", ("40", "70", "110"), 0), ("yaw", ("0", "30", "45"), 1)]:
        baseline = None
        for level in levels:
            chosen = {}
            scales = []
            for f in frames:
                setup = f["setup"]
                if (setup["dist"], setup["yaw"]) != ((level, "0") if axis == "dist" else ("40", level)):
                    continue
                if f["fixture_id"] not in ([ladder] if f["family"] == "ladder" else [0, 1, 2]):
                    continue
                scales.append(f["localize"]["geometry"]["px_per_canvas_px"])
                for (fid, field), row in data.items():
                    if fid == f["frame_id"]:
                        chosen[row["cluster"], field] = row
            if len(chosen) != 74 or len(scales) != 4:
                raise ValueError("Unexpected photo cohort")
            if baseline is None:
                baseline = chosen
            compare(f"{axis}={level} scale={np.median(scales):.3f}", baseline, chosen)


def main():
    root = Path("results/runs")
    photos(root)
    arms = {}
    for decoder in ("opencv", "hlg-sdr"):
        for engine in ("tesseract", "rapidocr-rec"):
            for filt in ("basic", "none", "stretch", "clahe", "otsu"):
                name = f"video-{decoder}_{engine}_{filt}"
                data, frames = read(root / "sweep" / name)
                arms[decoder, engine, filt] = data
                base = arms[decoder, engine, "basic"]
                compare(name, base, data)
                if filt == "basic" and engine == "tesseract":
                    for key in ("edge_contrast", "text_softness_vs_ref", "mae_vs_reference"):
                        print(key, round(np.median([f["quality"][key] for f in frames]), 3))
                    print("marker RMS", np.median([f["localize"]["rms_px"] for f in frames]))
    for engine in ("tesseract", "rapidocr-rec"):
        compare("decode " + engine, arms["opencv", engine, "basic"], arms["hlg-sdr", engine, "basic"])
    a = arms["hlg-sdr", "tesseract", "basic"]
    ref, _ = read(root / "a-pilot-0_video-hlg-sdr_tesseract", "reference")
    match(a, ref)
    groups = Counter((r["group"] if r["cluster"].startswith("ladder:") else "table",
                      ref[k]["exact"]) for k, r in a.items() if not r["exact"])
    print("misses by group and reference exact", groups)
    temporal("pilot", a)
    for filt in ("basic", "none"):
        b = arms["hlg-sdr", "rapidocr-rec", filt]
        compare("fallback " + filt, a, fallback(a, b))
        compare("agree " + filt, a, fallback(a, b, True))
    for i in range(4):
        prefix = f"results/desk-dry-{i}/runs/desk-dry-{i}_video-hlg-sdr_"
        a, _ = read(prefix + "tesseract")
        temporal(f"desk {i}", a)
        combined, _ = read(prefix + "tesseract_rank-rank-template+lex")
        temporal(f"combined {i}", combined)
        if i == 3:
            print("No paired RapidOCR run for desk 3")
            continue
        b, _ = read(prefix + "rapidocr-rec")
        compare(f"desk {i} agree", a, fallback(a, b, True))
        compare(f"desk {i} base", a, a)
        compare(f"desk {i} fallback", a, fallback(a, b))


if __name__ == "__main__":
    main()
