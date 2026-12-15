"""TH-dev-1 board cards scored against the hand history (RESEARCH_LOG E035). Offline, retrospective, covered session.

Labels: frames are aligned to hands by the fitted offset (scripts/th_board.py); a slot that shows a card in a hand
whose history lists that board card is labelled with it. Crops are fixed (tripod, fixed window).
Readers: tesseract on the rank corner (fair baseline), and nearest-template for rank and suit where the templates come
from OTHER hands of the same session (leave-one-hand-out). This is a dev session: nothing here is a held-out result.
Writes run format v1 under results/TH-dev-1/runs/. Every number comes from `ocrbench metrics`/`report`."""
import datetime as dt, json, sys
import cv2, numpy as np
sys.path.insert(0, "scripts")
from th_board import frames, occupancy, SLOT_X0, PITCH
from ocrbench import store, grammar
from ocrbench.ocr import get_engine
from ocrbench.ocr.base import prep_basic

OFFSET = -10.0          # fitted in th_board.py: hand-history seconds = video seconds - OFFSET
RANK = (5, 428, 45, 472)       # relative to slot x0, absolute y (1920-wide coordinates)
SUIT = (5, 474, 45, 506)
TEN = {"T": "10"}

def crop(img, i, box):
    x0 = SLOT_X0 + i * PITCH
    a, y0, b, y1 = box
    return img[2 * y0:2 * y1, 2 * (x0 + a):2 * (x0 + b)]

def build():
    hands = json.load(open("sessions/TH-dev-1/hands.json"))
    t0 = dt.datetime.strptime(hands[0]["ts"], "%Y/%m/%d %H:%M:%S")
    starts = [(dt.datetime.strptime(h["ts"], "%Y/%m/%d %H:%M:%S") - t0).total_seconds() for h in hands]
    fr = frames()
    ns = []
    imgs = {}
    for t, p in fr:
        img = cv2.imread(p)
        n, _ = occupancy(img)
        ns.append(n)
        imgs[t] = img
    items = []
    for j, (t, p) in enumerate(fr):
        tt = t - OFFSET
        k = max((i for i, s in enumerate(starts) if s <= tt), default=None)
        if k is None:
            continue
        board = hands[k]["board"].split()
        n = ns[j]
        stable = (j == 0 or ns[j - 1] == n) and (j == len(fr) - 1 or ns[j + 1] == n)
        if n == 0 or not stable or n > len(board):
            continue
        for i in range(n):
            c = board[i]
            r = TEN.get(c[0], c[0])
            items.append({"t": t, "hand": k, "slot": i, "rank": r, "suit": c[1],
                          "rank_img": crop(imgs[t], i, RANK), "suit_img": crop(imgs[t], i, SUIT)})
    return items

def feat(img, size=(24, 32)):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    g = cv2.resize(g, size, interpolation=cv2.INTER_AREA).astype(np.float32)
    g = (g - g.mean()) / (g.std() + 1e-6)
    return g.ravel()

def suit_feat(img):
    f = feat(img, (24, 16))
    hsv = cv2.cvtColor(cv2.resize(img, (24, 16), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)
    red = float(((hsv[..., 1] > 90) & (hsv[..., 2] > 90)).mean())
    return np.concatenate([f, [8.0 * red]])

def suit_shape(img):
    """Suit from colour and outline, no training. Thresholds read off the TH-dev-1 board cards (a dev session):
    red share of the crop separates hearts from diamonds, convex-hull solidity separates clubs from spades."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    red = float(((hsv[..., 1] > 90) & (hsv[..., 2] > 90)).mean())
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (0, 0), 1.5)
    _, m = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs:
        return "", 0.0
    c = max(cs, key=cv2.contourArea)
    sol = cv2.contourArea(c) / max(cv2.contourArea(cv2.convexHull(c)), 1.0)
    if red > 0.2:
        return ("h", min(1.0, abs(red - 0.42) * 8 + 0.5)) if red > 0.42 else ("d", min(1.0, abs(red - 0.42) * 8 + 0.5))
    return ("s", min(1.0, abs(sol - 0.92) * 8 + 0.5)) if sol > 0.92 else ("c", min(1.0, abs(sol - 0.92) * 8 + 0.5))


def nearest(x, bank, labels, exclude_hand, hands):
    best, bl = 1e9, None
    for b, l, h in zip(bank, labels, hands):
        if h == exclude_hand:
            continue
        d = float(np.mean((x - b) ** 2))
        if d < best:
            best, bl = d, l
    return bl, best

def main():
    items = build()
    print(len(items), "labelled card slots in", len({it['t'] for it in items}), "frames,",
          len({it['hand'] for it in items}), "hands")
    tess = get_engine("tesseract"); tess.load()
    g = grammar.get("fixture-v1")
    rbank = [feat(it["rank_img"]) for it in items]
    sbank = [suit_feat(it["suit_img"]) for it in items]
    hands_of = [it["hand"] for it in items]
    runs = {"tesseract": [], "tesseract+wl": [], "rapidocr-rec": [], "template-loho": [], "suit-shape": []}
    eng = {n: get_engine(n) for n in ("tesseract+wl", "rapidocr-rec")}
    for e in eng.values():
        e.load()
    frames_rows = {}
    for idx, it in enumerate(items):
        fid = f"TH-dev-1/t{it['t']:05.1f}"
        field = f"board{it['slot']}"
        base = {"frame_id": fid, "mode": "pipeline", "source": "physical-testing-hub", "split": "dev",
                "condition": "video", "axis": "physical",
                "setup": {"mount": "tripod", "display": "desktop", "capture": "video", "decode": "hlg-sdr"},
                "session_id": "TH-dev-1"}
        frames_rows[fid] = {**base, "fixture_id": it["hand"], "family": "th", "stage": "ok"}
        for name, e in (("tesseract", tess), ("tesseract+wl", eng["tesseract+wl"]), ("rapidocr-rec", eng["rapidocr-rec"])):
            raw, conf = e.recognize(prep_basic(it["rank_img"]), "rank")
            pred, valid = g.decode("rank", raw)
            runs[name].append({**base, "fixture_id": it["hand"], "family": "th", "field": field + "_rank",
                               "kind": "rank", "group": field, "gt": it["rank"], "legible": True, "raw": raw,
                               "pred": pred, "valid": valid, "conf": float(conf), "engine": name,
                               "stage": "ok", "error": None, "ms": {}, "cached": False})
        lab, cf = suit_shape(it["suit_img"])
        runs["suit-shape"].append({**base, "fixture_id": it["hand"], "family": "th", "field": field + "_suit",
                                   "kind": "suit", "group": field, "gt": it["suit"], "legible": True, "raw": lab,
                                   "pred": lab, "valid": True, "conf": float(cf), "engine": "suit-shape",
                                   "stage": "ok", "error": None, "ms": {}, "cached": False})
        # template readers, templates from other hands only
        for kind, bank, labels, x in (("rank", rbank, [i["rank"] for i in items], rbank[idx]),
                                      ("suit", sbank, [i["suit"] for i in items], sbank[idx])):
            lab, d = nearest(x, bank, labels, it["hand"], hands_of)
            runs["template-loho"].append({**base, "fixture_id": it["hand"], "family": "th", "field": f"{field}_{kind}",
                                          "kind": kind, "group": field, "gt": it[kind], "legible": True,
                                          "raw": lab, "pred": lab or "", "valid": True,
                                          "conf": float(max(0.0, 1.0 - d / 2.0)), "engine": "template-loho",
                                          "stage": "ok", "error": None, "ms": {}, "cached": False})
    for name, preds in runs.items():
        fr = [{**r} for r in {p["frame_id"]: frames_rows[p["frame_id"]] for p in preds}.values()]
        man = {"label": f"TH-dev-1_cards_{name}", "source": "physical-testing-hub",
               "pipeline": {"engine": name, "route": None, "enhance": "basic", "grammar": "fixture-v1",
                            "localizer": "fixed-crops", "modes": ["pipeline"]},
               "policy": {"reject_thr": 0.5, "conf_thr": 0.8},
               "samples": {"n": len(fr), "splits": ["dev"], "sessions": ["TH-dev-1"], "families": ["th"]},
               "disclaimer": "Physical GGPoker Testing Hub session TH-dev-1, retrospective offline evaluation (E030, E035). "
                             "Dev session; labels from the hand history; template readers use other hands of the same session. Not a held-out result."}
        out = store.write_run(f"results/TH-dev-1/runs/TH-dev-1_cards_{name}", man, fr, preds)
        print(out)

if __name__ == "__main__":
    main()
