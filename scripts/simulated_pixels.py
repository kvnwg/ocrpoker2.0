"""Simulated isolated text. Run with PYTHONPATH=src and Tesseract 5 available."""
import csv
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np

from ocrbench.ocr.base import prep_basic, prep_stretch


def draw(label, height):
    canvas = np.full((96, 448, 3), 245, np.uint8)
    cv2.putText(canvas, label, (28, 70), cv2.FONT_HERSHEY_SIMPLEX, 2, (25,)*3, 4, cv2.LINE_AA)
    return cv2.resize(canvas, (round(448 * height / 96), height), interpolation=cv2.INTER_AREA)


def variants(label):
    sharp = draw(label, 20)
    blur = cv2.GaussianBlur(sharp, (5, 5), .85)
    shifted = cv2.warpAffine(sharp, np.float32([[1, 0, 0], [0, 1, 5]]),
                             sharp.shape[1::-1], borderValue=(245,)*3)
    yield "large", prep_basic(draw(label, 32))
    yield "small", prep_basic(sharp)
    clean = prep_basic(sharp)
    yield "small_unsharp", cv2.addWeighted(clean, 2, cv2.GaussianBlur(clean, (0, 0), 3), -1, 0)
    yield "shift5", prep_basic(shifted)
    yield "blur", prep_basic(blur)
    yield "blur_stretch", prep_stretch(blur)
    enlarged = prep_basic(blur)
    yield "blur_unsharp", cv2.addWeighted(enlarged, 2, cv2.GaussianBlur(enlarged, (0, 0), 3), -1, 0)


def main(seed):
    print("seed", seed)
    exe = shutil.which("tesseract") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    rng = np.random.default_rng(seed)
    labels = ["".join(rng.choice(list("ABCDEFGHJKLMNPQRSTUVWXYZ23456789"), 6)) for _ in range(48)]
    cases = [(i, label, arm, img) for i, label in enumerate(labels) for arm, img in variants(label)]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "batch.tif"
        if not cv2.imwritemulti(str(path), [c[3] for c in cases]):
            raise IOError("TIFF batch failed")
        result = subprocess.run([exe, str(path), "stdout", "-l", "eng", "--psm", "7", "tsv"],
                                env=dict(os.environ, OMP_THREAD_LIMIT="1"), capture_output=True,
                                check=True, encoding="utf8")
    words = [[] for _ in cases]
    pages = set()
    for row in csv.DictReader(result.stdout.splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE):
        idx = int(row["page_num"]) - 1
        pages.add(idx)
        if row["level"] == "5":
            words[idx].append((row["text"], float(row["conf"])))
    if pages != set(range(len(cases))):
        raise RuntimeError("Incomplete OCR batch")
    results = {}
    for (i, label, arm, _), tokens in zip(cases, words):
        text = "".join(t for t, _ in tokens)
        accepted = bool(text) and min(c for _, c in tokens) >= 50
        results.setdefault(arm, []).append((text == label, accepted))
    for arm, values in results.items():
        print(arm, "raw, correct accepted, wrong accepted, rejected",
              sum(x for x, _ in values), sum(x and y for x, y in values),
              sum(not x and y for x, y in values), sum(not y for _, y in values))
        if "_" in arm:
            pairs = list(zip(results[arm.split("_")[0]], values))
            print("raw gains/losses", sum(not a[0] and b[0] for a, b in pairs),
                  sum(a[0] and not b[0] for a, b in pairs))


if __name__ == "__main__":
    main(2334)
    main(2462)
