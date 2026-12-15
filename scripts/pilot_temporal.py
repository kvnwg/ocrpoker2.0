"""Offline temporal sampling sensitivity on the original controlled pilot."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from ocrbench import grammar, layout, metrics, stages, store, video
from ocrbench.ocr.base import prep_basic
from pilot_cross import recognize


def midpoints(indices):
    indices = sorted(indices)
    if len(indices) != 5 or any(b - a < 2 for a, b in zip(indices, indices[1:])):
        raise ValueError("Need five distinct, spaced frames")
    return [(a + b) // 2 for a, b in zip(indices, indices[1:])]


def main(path, output, previous):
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
    selected, outer, new_frames = {}, set(), []
    for cluster in sorted(set(clusters.values())):
        group = {int(f["frame_id"].split("/f")[-1]): f for f in frames
                 if clusters[f["frame_id"]] == cluster}
        indices = sorted(group)
        mids = midpoints(indices)
        outer.update(group[n]["frame_id"] for n in indices[::2])
        first = group[indices[0]]
        for n in mids:
            frame = dict(frame_id=f"video/IMG_2334.MOV/f{n:05d}", family=first["family"],
                         fixture_id=first["fixture_id"])
            if n in selected or frame["frame_id"] in clusters:
                raise ValueError("Repeated frame")
            selected[n] = (frame, first["frame_id"])
            new_frames.append(frame)
    if len(selected) != 36:
        raise ValueError("Unexpected pilot cohort")
    select = "+".join(f"eq(n\\,{n})" for n in sorted(selected))
    filters = "select=" + select + ",scale=in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le"
    cmd = [os.getenv("FFMPEG", "ffmpeg"), "-v", "error", "-i", str(path), "-map", "0:v:0",
           "-vf", filters, "-vsync", "0", "-f", "rawvideo", "-"]
    rows = []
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
            images = [prep_basic(stages.extract(card, region)) for region in regions]
            for region, (raw, conf) in zip(regions, recognize(images, Path(tmp))):
                pred, valid = grammar.get("fixture-v1").decode(region.kind, raw)
                rows.append(dict(frame_id=frame["frame_id"], field=region.name, kind=region.kind,
                                 gt=truth[original, region.name], raw=raw, pred=pred, valid=valid, conf=conf))
        if proc.stdout.read() or proc.wait():
            raise RuntimeError("FFmpeg output mismatch")
    with (output / "midpoints.json").open("x") as fp:
        json.dump(dict(frames=new_frames, predictions=rows), fp)
    report(baseline, rows, frames + new_frames, outer)


def report(baseline, rows, frames, outer):
    clusters = metrics.cluster_map(frames)
    arms = {5: baseline, 3: [p for p in baseline if p["frame_id"] in outer],
            4: rows, 9: baseline + rows}
    reference = None
    for count, data in arms.items():
        if len({(p["frame_id"], p["field"]) for p in data}) != len(data):
            raise ValueError("Repeated observation")
        votes = metrics.vote_rows(metrics.score(data, metrics.Policy(), clusters))
        if len(votes) != 168 or any(v["n_frames"] != count for v in votes):
            raise ValueError("Incomplete arm")
        keys = [(v["cluster"], v["field"], v["gt"]) for v in votes]
        if reference is None:
            reference = keys
        if keys != reference:
            raise ValueError("Unpaired arms")
        for family in ("ladder", "table", "all"):
            sub = [v for v in votes if family == "all" or v["cluster"].startswith(family + ":")]
            print(count, family, sum(v["exact"] for v in sub), sum(v["silent_wrong"] for v in sub),
                  sum(v["abstain"] for v in sub))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
