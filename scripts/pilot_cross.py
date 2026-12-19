"""Offline A-pilot-0 decoder x geometry replay. Run from root with src on PYTHONPATH."""
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import cv2
import numpy as np

from ocrbench import grammar, layout, metrics, stages, store, video
from ocrbench.ocr.base import prep_basic


def recognize(images, directory):
    path = directory / "batch.tif"
    if not cv2.imwritemulti(str(path), images):
        raise IOError("TIFF write failed")
    result = subprocess.run([os.getenv("TESSERACT_CMD", "tesseract"), str(path), "stdout",
                             "-l", "eng", "--oem", "1", "--psm", "7", "tsv"],
                            env=dict(os.environ, OMP_THREAD_LIMIT="1"), check=True,
                            capture_output=True, encoding="utf8")
    words = [[] for _ in images]
    pages = set()
    for row in csv.DictReader(result.stdout.splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE):
        index = int(row["page_num"]) - 1
        pages.add(index)
        if row["level"] == "5" and row["text"].strip() and float(row["conf"]) >= 0:
            words[index].append((row["text"].strip(), int(float(row["conf"])) / 100))
    if pages != set(range(len(images))):
        raise RuntimeError("Incomplete OCR batch")
    return [("".join(t for t, _ in w), float(np.mean([c for _, c in w])) if w else 0.)
            for w in words]


def contrasts(rows, frames):
    clusters = metrics.cluster_map(frames)
    scored = {k: metrics.score(v, metrics.Policy(), clusters) for k, v in rows.items()}
    for a, b in [("OH", "OO"), ("HO", "OO"), ("HH", "HO"), ("HH", "OH"),
                 ("HH", "OO"), ("HH_sharp", "HH")]:
        for key in ("exact_match", "correct_output_coverage", "accepted_incorrect_rate"):
            d = metrics.paired_diff(frames, scored[a], frames, scored[b], clusters, metric=key)
            print(a, "minus", b, key, *[round(100*x, 2) for x in [d["diff"], *d["ci"]]])
    for k in ("HH", "HH_sharp"):
        votes = metrics.vote_rows(scored[k])
        print(k, len(votes), sum(x["exact"] for x in votes), sum(x["silent_wrong"] for x in votes))


def main(path, output):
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
    cap = cv2.VideoCapture(str(path))
    localize = stages.ArucoLocalizer()
    arms = ("OO", "OH", "HO", "HH", "HH_sharp")
    rows = {a: [] for a in arms}
    with tempfile.TemporaryDirectory() as tmp, subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for n in range(max(selected) + 1):
            if not cap.grab():
                raise RuntimeError(f"Missing frame {n}")
            if n not in selected:
                continue
            frame = selected[n]
            ok, original = cap.retrieve()
            rgb = np.frombuffer(proc.stdout.read(1080 * 1920 * 6), "<u2").reshape(1080, 1920, 3)
            pixels = {"O": original, "H": video.hlg_to_sdr(rgb)}
            geo = {k: localize(img) for k, img in pixels.items()}
            regions = layout.scored_regions(frame["family"])
            images, keys = [], []
            for arm in arms:
                geom = geo[arm[1]]
                if not geom.ok or geom.family != frame["family"]:
                    raise ValueError((n, arm, geom.record()))
                card = stages.warp(pixels[arm[0]], geom)
                if stages.identify(card) != frame["fixture_id"]:
                    raise ValueError(("identity", n, arm))
                for region in regions:
                    image = prep_basic(stages.extract(card, region))
                    if arm.endswith("_sharp"):
                        image = cv2.addWeighted(image, 2, cv2.GaussianBlur(image, (0, 0), 3), -1, 0)
                    images.append(image)
                    keys.append((arm, region))
            for (arm, region), (raw, conf) in zip(keys, recognize(images, Path(tmp))):
                pred, valid = grammar.get("fixture-v1").decode(region.kind, raw)
                fid = frame["frame_id"]
                rows[arm].append(dict(frame_id=fid, field=region.name, kind=region.kind,
                                      gt=truth[fid, region.name], raw=raw, pred=pred, valid=valid, conf=conf))
        cap.release()
        if proc.stdout.read() or proc.wait():
            raise RuntimeError("FFmpeg output mismatch")
    with (output / "predictions.json").open("x") as fp:
        json.dump(rows, fp)
    clusters = metrics.cluster_map(frames)
    contrasts(rows, frames)
    for arm, data in rows.items():
        scored = metrics.score(data, metrics.Policy(), clusters)
        for family in ("all", "ladder", "table"):
            sub = [r for r in scored if family == "all" or r["cluster"].startswith(family + ":")]
            print(arm, family, len(sub), sum(r["exact"] for r in sub),
                  sum(r["accepted"] and r["exact"] for r in sub),
                  sum(r["accepted"] and not r["exact"] for r in sub))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
