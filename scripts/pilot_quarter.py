"""Controlled ladder pilot: fixture-disjoint threshold selection and new quarter frames."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from ocrbench import grammar, layout, metrics, stages, store, video
from ocrbench.ocr import get_engine
from ocrbench.ocr.base import prep_basic
from pilot_cross import recognize
from pilot_temporal import midpoints


def select_threshold(train, held):
    if not train or any(p["fixture_id"] == held for p in train):
        raise ValueError("Empty or overlapping training fold")
    candidates = []
    for t in (.5, .6, .7, .8, .9, .95, .99, 1.):
        scored = metrics.score(train, metrics.Policy(reject_thr=t))
        good = sum(r["accepted"] and r["exact"] for r in scored)
        bad = sum(r["accepted"] and not r["exact"] for r in scored)
        if 100 * bad <= len(train) and good:
            candidates.append((good, -bad, t))
    return max(candidates)[2] if candidates else None


def fit():
    run = store.load_run("results/runs/sweep/video-hlg-sdr_rapidocr-rec_none")
    _, rows = run.select("pipeline")
    rows = [r for r in rows if r["family"] == "ladder"]
    thresholds = {}
    for held in range(3):
        train = [r for r in rows if r["fixture_id"] != held]
        test = [r for r in rows if r["fixture_id"] == held]
        if len(train) != 200 or len(test) != 100 or {r["gt"] for r in train} & {r["gt"] for r in test}:
            raise ValueError("Invalid fold or shared target strings")
        thresholds[held] = select_threshold(train, held)
    return thresholds


def main(path, output):
    thresholds = fit()
    print("Fold thresholds", thresholds)
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "88f6273daa69896966d589d40b61c7ca44f467ee1fe0008aace2e5e1d207de07"):
        raise ValueError("Expected original pilot")
    output.mkdir(exist_ok=False)
    run = store.load_run("results/runs/a-pilot-0_video-hlg-sdr_tesseract")
    frames, preds = run.select("pipeline")
    truth = {(p["frame_id"], p["field"]): p["gt"] for p in preds}
    clusters = metrics.cluster_map(frames)
    selected, new_frames = {}, []
    for cluster in sorted(set(clusters.values())):
        if not cluster.startswith("ladder:"):
            continue
        group = {int(f["frame_id"].split("/f")[-1]): f for f in frames
                 if clusters[f["frame_id"]] == cluster}
        indices = sorted(group)
        mids = [(a + b) // 2 for a, b in zip(indices, midpoints(indices))]
        first = group[indices[0]]
        for n in mids:
            frame = dict(frame_id=f"video/IMG_2334.MOV/f{n:05d}", family=first["family"],
                         fixture_id=first["fixture_id"])
            if n in midpoints(indices) or n in selected or frame["frame_id"] in clusters:
                raise ValueError("Repeated frame")
            selected[n] = (frame, first["frame_id"])
            new_frames.append(frame)
    if len(selected) != 12:
        raise ValueError("Unexpected pilot cohort")
    select = "+".join(f"eq(n\\,{n})" for n in sorted(selected))
    filters = "select=" + select + ",scale=in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le"
    cmd = [os.getenv("FFMPEG", "ffmpeg"), "-v", "error", "-i", str(path), "-map", "0:v:0",
           "-vf", filters, "-vsync", "0", "-f", "rawvideo", "-"]
    engine = get_engine("rapidocr-rec")
    engine.load()
    print("RapidOCR", engine.version())
    arms = {"rapid": [], "tess": []}
    with tempfile.TemporaryDirectory() as tmp, subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for n, (frame, original) in sorted(selected.items()):
            rgb = np.frombuffer(proc.stdout.read(1080 * 1920 * 6), "<u2").reshape(1080, 1920, 3)
            image = video.hlg_to_sdr(rgb)
            geom = stages.ArucoLocalizer()(image)
            if not geom.ok or geom.family != frame["family"]:
                raise ValueError(n)
            card = stages.warp(image, geom)
            if stages.identify(card) != frame["fixture_id"]:
                raise ValueError(n)
            regions = layout.scored_regions(geom.family)
            crops = [stages.extract(card, r) for r in regions]
            reads = recognize([prep_basic(c) for c in crops], Path(tmp))
            for region, crop, tess in zip(regions, crops, reads):
                rapid = engine.recognize(crop, region.kind)
                for name, (raw, conf) in (("rapid", rapid), ("tess", tess)):
                    pred, valid = grammar.get("fixture-v1").decode(region.kind, raw)
                    arms[name].append(dict(frame_id=frame["frame_id"], field=region.name,
                                           kind=region.kind, gt=truth[original, region.name],
                                           fixture_id=frame["fixture_id"], raw=raw, pred=pred,
                                           valid=valid, conf=conf))
        if proc.stdout.read() or proc.wait():
            raise RuntimeError("FFmpeg output mismatch")
    with (output / "quarter.json").open("x") as fp:
        json.dump(dict(arms=arms, frames=new_frames, thresholds=thresholds), fp)
    report(arms, new_frames, thresholds)


def report(arms, frames, thresholds):
    cl = metrics.cluster_map(frames)
    for name in ("tess", "rapid", "calibrated"):
        data = arms["rapid" if name == "calibrated" else name]
        if len(data) != 240 or len({(r["frame_id"], r["field"]) for r in data}) != 240:
            raise ValueError("Incomplete arm")
        scored = []
        for i in range(3):
            t = thresholds[i] if name == "calibrated" else .5
            rows = [r for r in data if r["fixture_id"] == i]
            fold = metrics.score(rows, metrics.Policy(reject_thr=t if t is not None else .5), cl)
            if t is None:
                for r in fold:
                    r.update(accepted=False, rejected=True, confident_wrong=False)
            scored.extend(fold)
            print(name, i, sum(r["accepted"] and r["exact"] for r in fold),
                  sum(r["accepted"] and not r["exact"] for r in fold))
        votes = metrics.vote_rows(scored)
        if len(votes) != 60 or any(v["n_frames"] != 4 for v in votes):
            raise ValueError("Unexpected voting groups")
        print(name, "raw, good, wrong, voted good, voted wrong", sum(r["exact"] for r in scored),
              sum(r["accepted"] and r["exact"] for r in scored),
              sum(r["accepted"] and not r["exact"] for r in scored),
              sum(v["exact"] for v in votes), sum(v["silent_wrong"] for v in votes))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
