"""Quick check (E025): does a light blur before reading remove monitor-pixel stripes? Exploration on dry-run frames only.
    python scripts/moire_blur_test.py [frames_dir]"""
import os, json, glob, collections
os.environ.setdefault("OMP_THREAD_LIMIT", "1")
from multiprocessing import Pool
import cv2, numpy as np
from ocrbench import stages as S, layout as L, fixtures as F
from ocrbench.ocr import get_engine
from ocrbench.ocr.base import prep_basic

VARIANTS = {"basic": None, "g0.8": ("g", 0.8), "g1.2": ("g", 1.2), "g1.8": ("g", 1.8), "med3": ("m", 3), "down2": ("d", 2)}
import sys
FRAMES = sys.argv[1] if len(sys.argv) > 1 else "sessions/desk-dry-0/video_frames/IMG_2462/hlg-sdr"

def job(path):
    eng = get_engine("tesseract"); eng.load()
    img = cv2.imread(path)
    g = S.ArucoLocalizer()(img); canon = S.warp(img, g)
    fid = S.identify(canon); fam = g.family
    gt = F.ground_truth(fid, fam)
    out = []
    for r in L.scored_regions(fam):
        crop = S.extract(canon, r)
        for name, v in VARIANTS.items():
            c = crop
            if v and v[0] == "g": c = cv2.GaussianBlur(crop, (0, 0), v[1])
            if v and v[0] == "m": c = cv2.medianBlur(crop, v[1])
            if v and v[0] == "d": c = cv2.resize(cv2.resize(crop, None, fx=1/v[1], fy=1/v[1], interpolation=cv2.INTER_AREA), (crop.shape[1], crop.shape[0]), interpolation=cv2.INTER_CUBIC)
            raw, _ = eng.recognize(prep_basic(c), r.kind)
            out.append((name, fam, r.kind, GR.decode(r.kind, raw)[0] == gt[r.name]))
    return out

GR = None
def init():
    global GR
    from ocrbench import grammar
    GR = grammar.get("fixture-v1")

if __name__ == "__main__":
    paths = sorted(glob.glob(f"{FRAMES}/f*.png"))
    with Pool(4, initializer=init) as p:
        res = [x for r in p.map(job, paths) for x in r]
    c = collections.defaultdict(lambda: [0, 0])
    for name, fam, kind, ok in res:
        for k in (f"{name}|all", f"{name}|{fam}:{kind}"):
            c[k][0] += ok; c[k][1] += 1
    keys = sorted({k.split("|")[1] for k in c})
    print("variant  " + "  ".join(keys))
    for v in VARIANTS:
        print(v.ljust(8), "  ".join(f"{c[f'{v}|{k}'][0]}/{c[f'{v}|{k}'][1]}" for k in keys))
