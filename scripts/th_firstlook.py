"""First look at TH-dev-1: fixed crops (hand-made layout from one frame), two engines, no labels."""
import os, glob, json, re, sys
os.environ.setdefault("OMP_THREAD_LIMIT", "1")
import cv2
from multiprocessing import Pool
from ocrbench.ocr import get_engine
from ocrbench.ocr.base import prep_basic
# (x0, y0, x1, y1) in 1920x1080 units; x2 for the 4K frames
R = {"pot": (795, 383, 1000, 422),
     "tl_name": (295, 285, 415, 320), "tl_stack": (300, 320, 410, 362),
     "top_name": (820, 205, 970, 245), "top_stack": (845, 242, 948, 284),
     "r_name": (1398, 743, 1502, 780), "r_stack": (1398, 778, 1502, 820),
     "bl_name": (198, 720, 368, 759), "bl_stack": (225, 756, 335, 800),
     "hero_name": (825, 897, 930, 937), "hero_stack": (820, 938, 932, 988)}
OUT = sys.argv[1]
def crop(img, k):
    x0, y0, x1, y1 = [2 * v for v in R[k]]
    return img[y0:y1, x0:x1]
def job(p):
    img = cv2.imread(p); res = []
    for e in ("tesseract", "rapidocr-rec"):
        eng = get_engine(e); eng.load()
        for k in R:
            c = crop(img, k)
            # white or coloured text on dark: invert to dark-on-light before the usual preprocessing
            g = 255 - cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)
            t, conf = eng.recognize(prep_basic(cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)), "amount" if ("stack" in k or k == "pot") else "name")
            res.append({"frame": os.path.basename(p), "field": k, "engine": e, "raw": t, "conf": round(float(conf), 3)})
    return res
if __name__ == "__main__":
    ps = sorted(glob.glob("sessions/TH-dev-1/frames/t*.png"))
    os.makedirs(OUT, exist_ok=True)
    with Pool(4) as pool:
        rows = [r for rr in pool.map(job, ps) for r in rr]
    with open(f"{OUT}/reads.jsonl", "w") as fh:
        for r in rows: fh.write(json.dumps(r) + "\n")
    # crops contact sheet for one frame
    img = cv2.imread(ps[30])
    for k in R: cv2.imwrite(f"{OUT}/crop_{k}.png", crop(img, k))
    print(len(rows))
