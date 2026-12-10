"""TH-dev-1: board-card occupancy per frame and time alignment to the hand history (RESEARCH_LOG E035).
Offline, retrospective, covered session only. Uses hand start times from sessions/TH-dev-1/hands.json."""
import glob, json, re, datetime as dt
import cv2, numpy as np

SLOT_X0, PITCH, CARD_W = 583, 126, 110          # 1920-wide coordinates, fixed tripod and window
CARD_Y0, CARD_Y1 = 425, 570

def frames():
    out = []
    for p in sorted(glob.glob("sessions/TH-dev-1/frames/t*.png")):
        out.append((float(re.search(r"t([\d.]+)\.png", p).group(1)), p))
    return sorted(out)

def slot_white(img, i):
    """Share of near-white pixels in the middle of board slot i (a card face is white, felt is green)."""
    x0 = SLOT_X0 + i * PITCH
    # left edge strip: white on a real card, dark green on the "rabbit hunt" placeholder
    r = img[2 * (CARD_Y0 + 60):2 * (CARD_Y1 - 20), 2 * (x0 + 8):2 * (x0 + 20)]
    return float(((r.min(axis=2) > 170)).mean())

def occupancy(img):
    w = [slot_white(img, i) for i in range(5)]
    return sum(x > 0.5 for x in w), w

if __name__ == "__main__":
    hands = json.load(open("sessions/TH-dev-1/hands.json"))
    t0 = dt.datetime.strptime(hands[0]["ts"], "%Y/%m/%d %H:%M:%S")
    starts = [(dt.datetime.strptime(h["ts"], "%Y/%m/%d %H:%M:%S") - t0).total_seconds() for h in hands]
    nb = [len(h["board"].split()) for h in hands]
    fr = frames()
    occ = []
    for t, p in fr:
        n, w = occupancy(cv2.imread(p))
        occ.append((t, n))
    json.dump(occ, open("sessions/TH-dev-1/occupancy.json", "w"))
    best = None
    for c in np.arange(-20, 20.5, 1.0):
        bad = 0
        for t, n in occ:
            tt = t - c                      # time in hand-history seconds, relative to hand 1 start
            k = max(i for i, s in enumerate(starts) if s <= tt) if tt >= starts[0] else None
            if k is None:
                continue
            bad += n > nb[k]                # a frame may not show more board cards than the hand ever reaches
        if best is None or bad < best[0]:
            best = (bad, c)
        print(f"offset {c:+5.1f}s  frames showing more board cards than the hand reaches: {bad}")
    print("best", best)
