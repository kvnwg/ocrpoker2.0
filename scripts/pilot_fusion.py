"""Offline five-frame pixel fusion on the frozen pilot cohort."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import argparse
import tempfile

import cv2
import numpy as np

from ocrbench import grammar, layout, metrics, stages, store, video
from ocrbench.ocr.base import prep_basic
from pilot_cross import recognize


def fuse(crops):
    if len(crops) != 5:
        raise ValueError("Five aligned crops required")
    stack = np.stack(crops)
    return {"mean": np.rint(stack.mean(axis=0)).astype(np.uint8),
            "median": np.median(stack, axis=0).astype(np.uint8)}


def register(crops):
    """Refine residual translations to the central exposure, without reading labels."""
    if len(crops) != 5 or any(c.shape != crops[2].shape for c in crops):
        raise ValueError("Five equal-sized crops required")
    target = cv2.cvtColor(crops[2], cv2.COLOR_BGR2GRAY)
    aligned, shifts = list(crops), []
    for i in (0, 1, 3, 4):
        src = cv2.cvtColor(crops[i], cv2.COLOR_BGR2GRAY)
        try:
            score, warp = cv2.findTransformECC(
                target, src, np.eye(2, 3, dtype=np.float32), cv2.MOTION_TRANSLATION,
                (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 40, 1e-5))
        except cv2.error as exc:
            if exc.code != cv2.Error.StsNoConv:
                raise
            shifts.append(None)
            continue
        distance = float(np.linalg.norm(warp[:, 2]))
        if not (score >= .8 and distance <= 3):
            shifts.append(None)
            continue
        shifts.append(distance)
        aligned[i] = cv2.warpAffine(crops[i], warp, target.shape[::-1],
                                    flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                                    borderMode=cv2.BORDER_REPLICATE)
    return aligned, shifts


def main(path, output, refine=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "88f6273daa69896966d589d40b61c7ca44f467ee1fe0008aace2e5e1d207de07"):
        raise ValueError("Expected original pilot")
    output.mkdir(exist_ok=False)
    run = store.load_run("results/runs/a-pilot-0_video-hlg-sdr_tesseract")
    frames, preds = run.select("pipeline")
    truth = {(p["frame_id"], p["field"]): p["gt"] for p in preds}
    selected = {int(f["frame_id"].split("/f")[-1]): f for f in frames}
    if len(selected) != 45 or len(truth) != 840:
        raise ValueError("Unexpected pilot cohort")
    select = "+".join(f"eq(n\\,{n})" for n in sorted(selected))
    filters = "select=" + select + ",scale=in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le"
    cmd = [os.getenv("FFMPEG", "ffmpeg"), "-v", "error", "-i", str(path), "-map", "0:v:0",
           "-vf", filters, "-vsync", "0", "-f", "rawvideo", "-"]
    groups = {}
    with tempfile.TemporaryDirectory() as tmp, subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for n, frame in sorted(selected.items()):
            rgb = np.frombuffer(proc.stdout.read(1080 * 1920 * 6), "<u2").reshape(1080, 1920, 3)
            image = video.hlg_to_sdr(rgb)
            geom = stages.ArucoLocalizer()(image)
            if not geom.ok or geom.family != frame["family"]:
                raise ValueError(n)
            card = stages.warp(image, geom)
            if stages.identify(card) != frame["fixture_id"]:
                raise ValueError(n)
            for region in layout.scored_regions(geom.family):
                key = (geom.family, frame["fixture_id"], region.name)
                groups.setdefault(key, []).append((frame["frame_id"], region.kind,
                                                    stages.extract(card, region).copy()))
        if proc.stdout.read() or proc.wait():
            raise RuntimeError("FFmpeg output mismatch")
        images, keys, shifts = [], [], []
        for (family, number, field), samples in sorted(groups.items()):
            ids = [s[0] for s in samples]
            labels = {truth[fid, field] for fid in ids}
            if len(set(ids)) != 5 or len(labels) != 1:
                raise ValueError("Unstable fixture or duplicate frames")
            crops = [s[2] for s in samples]
            if refine:
                crops, distances = register(crops)
                shifts.extend(distances)
            for arm, crop in fuse(crops).items():
                images.append(prep_basic(crop))
                keys.append((arm, ids, field, samples[0][1], next(iter(labels))))
        rows = {"mean": [], "median": []}
        for key, (raw, conf) in zip(keys, recognize(images, Path(tmp))):
            arm, ids, field, kind, gt = key
            pred, valid = grammar.get("fixture-v1").decode(kind, raw)
            rows[arm].append(dict(frame_id=ids[0], members=ids, field=field, kind=kind, gt=gt,
                                  raw=raw, pred=pred, valid=valid, conf=conf))
    if refine:
        with (output / "shifts.json").open("x") as fp:
            json.dump(shifts, fp)
    with (output / "fusion.json").open("x") as fp:
        json.dump(rows, fp)


def report(rows, baseline, frames):
    clusters = metrics.cluster_map(frames)
    key = lambda r: (r["cluster"], r["field"])
    base = metrics.score(baseline, metrics.Policy(), clusters)
    truth = {(r["frame_id"], r["field"]): r["gt"] for r in baseline}
    if len(truth) != 840 or len(baseline) != 840:
        raise ValueError("Missing or duplicated baseline keys")
    support = {}
    for r in base:
        if r["accepted"]:
            support.setdefault(key(r), set()).add(r["pred"])
    votes = metrics.vote_rows(base)
    if len(votes) != 168 or any(v["n_frames"] != 5 for v in votes):
        raise ValueError("Incomplete baseline")
    arms = {"vote": {key(v): v["pred"] for v in votes}}
    for arm, preds in rows.items():
        paired = {(fid, p["field"]): p["gt"] for p in preds for fid in p["members"]}
        if paired != truth or any(len(p["members"]) != 5 or p["frame_id"] not in p["members"]
                                  or any(clusters[f] != clusters[p["frame_id"]] for f in p["members"])
                                  for p in preds):
            raise ValueError("Different source frames or labels")
        scored = metrics.score(preds, metrics.Policy(), clusters)
        arms[arm] = {key(r): r["pred"] if r["accepted"] else None for r in scored}
        if len(scored) != 168 or arms[arm].keys() != arms["vote"].keys():
            raise ValueError("Unpaired results")
    for arm in ("mean", "median"):
        arms["fallback_" + arm] = {k: v or arms[arm][k] for k, v in arms["vote"].items()}
    arms["fallback_both"] = {k: v or (arms["mean"][k] if arms["mean"][k] == arms["median"][k]
                                      else None) for k, v in arms["vote"].items()}
    arms["supported_both"] = {k: v or (arms["fallback_both"][k]
                                      if arms["fallback_both"][k] in support.get(k, set()) else None)
                               for k, v in arms["vote"].items()}
    for family in ("ladder", "table", "all"):
        subset = [v for v in votes if family == "all" or v["cluster"].startswith(family + ":")]
        for name, arm in arms.items():
            outputs = [arm[key(v)] for v in subset]
            correct = sum(p == v["gt"] for p, v in zip(outputs, subset))
            missing = outputs.count(None)
            print(family, name, correct, len(outputs) - correct - missing, missing)
            if family == "ladder":
                delta = np.array([[int(p == v["gt"]) - int(v["exact"]),
                                   int(p is not None and p != v["gt"]) - int(v["silent_wrong"])]
                                  for v, p in zip(subset, outputs)])
                groups = sorted({v["cluster"] for v in subset})
                totals = np.array([delta[[v["cluster"] == g for v in subset]].sum(0) for g in groups])
                draws = np.random.default_rng(20261203).integers(len(groups), size=(2000, len(groups)))
                print("correct/wrong change CI (pp)", np.percentile(
                    totals[draws].sum(1) * 100 / len(subset), [2.5, 97.5], axis=0).round(2).tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("path", "output", "previous"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--refine", action="store_true", help="Apply residual translation alignment")
    args = parser.parse_args()
    output, previous = args.output, args.previous
    main(args.path, output, args.refine)
    run = store.load_run("results/runs/a-pilot-0_video-hlg-sdr_tesseract")
    report(json.loads((output / "fusion.json").read_text()),
           json.loads(previous.read_text())["HH"], run.select("pipeline")[0])
