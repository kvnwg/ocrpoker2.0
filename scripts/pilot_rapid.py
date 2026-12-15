"""Replay RapidOCR on the controlled pilot's four interleaved ladder frames."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

from ocrbench import grammar, layout, metrics, stages, store, video
from ocrbench.ocr import get_engine
from ocrbench.ocr.base import prep_basic
from pilot_temporal import midpoints


def main(path, output, previous, temporal):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "88f6273daa69896966d589d40b61c7ca44f467ee1fe0008aace2e5e1d207de07"):
        raise ValueError("Expected original pilot")
    output.mkdir(exist_ok=False)
    run = store.load_run("results/runs/a-pilot-0_video-hlg-sdr_tesseract")
    frames, preds = run.select("pipeline")
    truth = {(p["frame_id"], p["field"]): p["gt"] for p in preds}
    baseline = json.loads(previous.read_text())["HH"]
    if len(baseline) != 840 or {(p["frame_id"], p["field"]): p["gt"] for p in baseline} != truth:
        raise ValueError("Baseline does not match pilot")
    clusters = metrics.cluster_map(frames)
    selected, new_frames = {}, []
    for cluster in sorted(set(clusters.values())):
        if not cluster.startswith("ladder:"):
            continue
        group = {int(f["frame_id"].split("/f")[-1]): f for f in frames
                 if clusters[f["frame_id"]] == cluster}
        indices = sorted(group)
        mids = midpoints(indices)
        first = group[indices[0]]
        for n in mids:
            frame = dict(frame_id=f"video/IMG_2334.MOV/f{n:05d}", family=first["family"],
                         fixture_id=first["fixture_id"])
            if n in selected or frame["frame_id"] in clusters:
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
    arms = {"none": [], "basic": []}
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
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
            for region in regions:
                crop = stages.extract(card, region)
                for name, img in (("none", crop), ("basic", prep_basic(crop))):
                    raw, conf = engine.recognize(img, region.kind)
                    pred, valid = grammar.get("fixture-v1").decode(region.kind, raw)
                    arms[name].append(dict(frame_id=frame["frame_id"], field=region.name,
                                           kind=region.kind, gt=truth[original, region.name],
                                           raw=raw, pred=pred, valid=valid, conf=conf))
        if proc.stdout.read() or proc.wait():
            raise RuntimeError("FFmpeg output mismatch")
    with (output / "rapid.json").open("x") as fp:
        json.dump(arms, fp)
    report(arms, frames + new_frames, baseline, json.loads(temporal.read_text())["predictions"])


def report(arms, frames, baseline, interleaved):
    clusters = metrics.cluster_map(frames)
    def ladder(rows):
        return [r for r in rows if r["frame_id"] in clusters and
                clusters[r["frame_id"]].startswith("ladder:")]

    def index(rows):
        return {(r["frame_id"], r["field"]): r["gt"] for r in rows}

    original, mid = ladder(baseline), ladder(interleaved)
    if len(original) != 300 or len(mid) != 240 or len(index(original + mid)) != 540:
        raise ValueError("Invalid temporal cohort")
    all_rows = metrics.score(original + mid, metrics.Policy(), clusters)
    persistent = {(v["cluster"], v["field"]) for v in metrics.vote_rows(all_rows)}
    persistent -= {(r["cluster"], r["field"]) for r in all_rows if r["exact"]}
    print("Persistent fields", len(persistent))
    for name, data in {"tesseract": mid, **arms}.items():
        if len(data) != 240 or index(data) != index(mid):
            raise ValueError("Unpaired predictions")
        scored = metrics.score(data, metrics.Policy(), clusters)
        votes = metrics.vote_rows(scored)
        if len(votes) != 60 or any(v["n_frames"] != 4 for v in votes):
            raise ValueError("Incomplete groups")
        print(name, "raw/accepted correct/wrong", sum(r["exact"] for r in scored),
              sum(r["exact"] and r["accepted"] for r in scored),
              sum(not r["exact"] and r["accepted"] for r in scored))
        for label, group in (("all", votes), ("persistent", [v for v in votes
                             if (v["cluster"], v["field"]) in persistent])):
            print(label, "correct/wrong/abstain", sum(v["exact"] for v in group),
                  sum(v["silent_wrong"] for v in group), sum(v["abstain"] for v in group))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
