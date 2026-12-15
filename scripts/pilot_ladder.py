"""Compare resampling or color channels on A-pilot-0 fixtures. No changes to defaults."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import cv2
import numpy as np

from ocrbench import grammar, layout, metrics, stages, store, video
from ocrbench.ocr.base import _polarity_fix, _resize_pad, prep_basic
from pilot_cross import recognize


def direct(image, H, r, method):
    # Match cv2.resize's half-pixel mapping while skipping the intermediate canvas.
    w, h = round(r.w * 64 / r.h), 64
    sx, sy = w / r.w, h / r.h
    transform = np.array([[sx, 0, (.5 - r.x)*sx - .5],
                          [0, sy, (.5 - r.y)*sy - .5], [0, 0, 1]])
    crop = cv2.warpPerspective(image, transform @ H, (w, h), flags=method)
    return prep_basic(crop)


def variants(image, geom, card, r):
    crop = stages.extract(card, r)
    yield "basic", prep_basic(crop)
    for height in (40, 96):
        gray = _polarity_fix(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY))
        yield str(height), cv2.cvtColor(_resize_pad(gray, height), cv2.COLOR_GRAY2BGR)
    for name, method in (("linear", cv2.INTER_LINEAR), ("cubic", cv2.INTER_CUBIC)):
        yield name, direct(image, geom.H, r, method)


def channels(image, geom, card, r):
    """Change only the grayscale input after the common canonical warp."""
    crop = stages.extract(card, r)
    yield "basic", prep_basic(crop)
    for channel, plane in zip(("blue", "green", "red"), cv2.split(crop)):
        yield channel, prep_basic(cv2.cvtColor(plane, cv2.COLOR_GRAY2BGR))


def main(path, output, experiment=variants, family="ladder"):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "88f6273daa69896966d589d40b61c7ca44f467ee1fe0008aace2e5e1d207de07"):
        raise ValueError("Expected original pilot")
    output.mkdir(exist_ok=False)
    run = store.load_run("results/runs/a-pilot-0_video-hlg-sdr_tesseract")
    frames, preds = run.select("pipeline")
    frames = [f for f in frames if f["family"] == family]
    truth = {(p["frame_id"], p["field"]): p["gt"] for p in preds}
    selected = {int(f["frame_id"].split("/f")[-1]): f for f in frames}
    if len(selected) != (15 if family == "ladder" else 30) or len(truth) != 840:
        raise ValueError("Unexpected pilot cohort")
    select = "+".join(f"eq(n\\,{n})" for n in sorted(selected))
    filters = "select=" + select + ",scale=in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le"
    cmd = [os.getenv("FFMPEG", "ffmpeg"), "-v", "error", "-i", str(path), "-map", "0:v:0",
           "-vf", filters, "-vsync", "0", "-f", "rawvideo", "-"]
    rows = {}
    with tempfile.TemporaryDirectory() as tmp, subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for n, frame in sorted(selected.items()):
            rgb = np.frombuffer(proc.stdout.read(1080 * 1920 * 6), "<u2").reshape(1080, 1920, 3)
            image = video.hlg_to_sdr(rgb)
            geom = stages.ArucoLocalizer()(image)
            if not geom.ok or geom.family != family:
                raise ValueError(n)
            card = stages.warp(image, geom)
            if stages.identify(card) != frame["fixture_id"]:
                raise ValueError(n)
            images, keys = [], []
            for region in layout.scored_regions(family):
                for arm, crop in experiment(image, geom, card, region):
                    images.append(crop)
                    keys.append((arm, region))
            for (arm, region), (raw, conf) in zip(keys, recognize(images, Path(tmp))):
                pred, valid = grammar.get("fixture-v1").decode(region.kind, raw)
                fid = frame["frame_id"]
                rows.setdefault(arm, []).append(dict(frame_id=fid, field=region.name, kind=region.kind,
                    gt=truth[fid, region.name], raw=raw, pred=pred, valid=valid, conf=conf))
        if proc.stdout.read() or proc.wait():
            raise RuntimeError("FFmpeg output mismatch")
    with (output / "predictions.json").open("x") as fp:
        json.dump(rows, fp)
    report(rows, frames)


def agreement(rows, clusters):
    """Retain an accepted grayscale read only with one accepted channel match."""
    def index(data):
        keyed = {(p["frame_id"], p["field"]): p for p in data}
        if len(keyed) != len(data):
            raise ValueError("Duplicate field")
        return keyed

    base = index(metrics.score(rows["basic"], metrics.Policy(), clusters))
    supported = set()
    for channel in ("blue", "green", "red"):
        other = index(metrics.score(rows[channel], metrics.Policy(), clusters))
        if base.keys() != other.keys():
            raise ValueError("Different field sets")
        for k, r in other.items():
            if r["gt"] != base[k]["gt"]:
                raise ValueError("Different labels")
            if r["accepted"] and r["pred"] == base[k]["pred"]:
                supported.add(k)
    return [r if k in supported else dict(r, accepted=False, rejected=True, confident_wrong=False)
            for k, r in base.items()]


def report(rows, frames):
    clusters = metrics.cluster_map(frames)
    baseline = metrics.score(rows["basic"], metrics.Policy(), clusters)
    expected = sum(len(layout.scored_regions(f["family"])) for f in frames)
    for arm, data in rows.items():
        if len(data) != expected or len({(p["frame_id"], p["field"]) for p in data}) != expected:
            raise ValueError("Incomplete cohort")
        scored = metrics.score(data, metrics.Policy(), clusters)
        summarize_arm(arm, scored, frames, baseline, clusters)
    if "green" in rows:
        summarize_arm("agreement", agreement(rows, clusters), frames, baseline, clusters)


def summarize_arm(arm, scored, frames, baseline, clusters):
    votes = metrics.vote_rows(scored)
    print(arm, sum(r["exact"] for r in scored), sum(r["accepted"] and r["exact"] for r in scored),
          sum(r["accepted"] and not r["exact"] for r in scored),
          sum(v["exact"] for v in votes), sum(v["silent_wrong"] for v in votes))
    for key in ("correct_output_coverage", "accepted_incorrect_rate"):
        print(key, metrics.paired_diff(frames, scored, frames, baseline, clusters, metric=key))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--channels", action="store_true", help="Compare individual channels instead of scale")
    parser.add_argument("--family", choices=("table", "ladder"), default="ladder")
    args = parser.parse_args()
    main(args.video, args.output, channels if args.channels else variants, args.family)
