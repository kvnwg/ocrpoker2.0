"""Proof of concept: train a small specialised recogniser on synthetic renders only (RESEARCH_LOG E022).

Training crops: fixture layouts rendered with RANDOM strings (not the fixture word pools), passed through
the simulated camera (degrade.py) with random settings, warped back with the true geometry, cropped and
enhanced exactly like the pipeline does. No physical frame is used for training.

    python scripts/train_crnn_poc.py --cards 1500 --minutes 20
Writes models/crnn_poc.pt (out of git) and models/crnn_poc.json (training log).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import string
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]

SYL = ["ka", "ri", "mo", "to", "ne", "la", "zu", "bel", "dor", "fin", "gra", "hex", "jo", "kre", "lun", "mar",
       "nix", "or", "pel", "qua", "ros", "sta", "tri", "ul", "vor", "wex", "yal", "zen", "ash", "cy", "dra", "ev"]


def rand_name(rng: random.Random, maxlen: int) -> str:
    r = rng.random()
    if r < 0.45:
        w = "".join(rng.choice(SYL) for _ in range(rng.randint(1, 3))).capitalize()
    elif r < 0.65:
        w = "".join(rng.choice(SYL) for _ in range(rng.randint(1, 3)))
    elif r < 0.85:
        w = "".join(rng.choice(string.ascii_letters) for _ in range(rng.randint(3, 8)))
    else:
        w = "".join(rng.choice(string.ascii_letters + string.digits) for _ in range(rng.randint(3, 10)))
    t = rng.random()
    if t < 0.3:
        w += "_" + str(rng.randrange(1, 1000))
    elif t < 0.55:
        w += str(rng.randrange(1, 10000))
    elif t < 0.65:
        w += "_" + "".join(rng.choice(SYL) for _ in range(rng.randint(1, 2))).capitalize()
    return w[:maxlen]


def rand_amount(rng: random.Random, lo: int, hi: int) -> str:
    return f"{int(math.exp(rng.uniform(math.log(lo), math.log(hi)))):,}"


def make_spec(F, L, fid: int, family: str, rng: random.Random):
    theme = rng.choice(["dark", "light"])
    texts = {}
    if family == "ladder":
        for s in L.LADDER_SIZES:
            texts[f"L{s:02d}_amount"] = rand_amount(rng, 1000, 10_000_000)
            texts[f"L{s:02d}_name"] = rand_name(rng, 10)
    else:
        for i in range(6):
            texts[f"seat{i}_name"] = rand_name(rng, 14)
            texts[f"seat{i}_stack"] = rand_amount(rng, 1, 1_000_000)
        texts["pot"] = rand_amount(rng, 1, 500_000)
        deck = [(r, s) for r in F.RANKS for s in F.SUITS]
        rng.shuffle(deck)
        for i, (r, s) in enumerate(deck[:5]):
            texts[f"board{i}_rank"], texts[f"board{i}_suit"] = r, s
    return F.FixtureSpec(fid, "train", theme, texts, family=family)


def make_card(seed: int):
    from ocrbench import degrade as D, fixtures as F, layout as L, stages as S
    from ocrbench.ocr.base import prep_basic
    from ocrbench.ocr.crnn import to_input

    rng = random.Random(seed)
    family = "ladder" if seed % 2 else "table"
    spec = make_spec(F, L, 10 + seed % 900, family, rng)
    orig = F.spec_for_id
    F.spec_for_id = lambda fid, fam="table": spec
    try:
        canon_src = F._render_ladder(spec.fid) if family == "ladder" else F._render_table(spec.fid)
    finally:
        F.spec_for_id = orig
    scale = rng.uniform(0.35, 1.1)
    d = D.Degradation("train", tilt_deg=rng.choice([-1, 1]) * rng.uniform(0, 35), scale=scale,
                      blur_sigma=rng.uniform(0, 1.8) if rng.random() < 0.7 else 0.0,
                      noise_sigma=rng.uniform(0, 6), exposure_ev=rng.uniform(-0.6, 0.6),
                      moire=rng.uniform(0, 0.5) if rng.random() < 0.5 else 0.0,
                      glare=rng.uniform(0, 0.35) if rng.random() < 0.15 else 0.0,
                      jpeg_quality=rng.randint(40, 95) if rng.random() < 0.6 else 0)
    frame, H = D.apply_with_geometry(canon_src, d, seed=seed)
    canon = S.warp(frame, S.oracle_geometry(np.linalg.inv(H), family))
    out = []
    for r in L.scored_regions(family):
        size = L.ladder_size(r.name)
        if size is not None and size * scale < 6:      # below about 6 camera px the label is not legible
            continue
        x = to_input(prep_basic(S.extract(canon, r)))
        out.append(((x * 255).astype(np.uint8), spec.texts[r.name]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cards", type=int, default=1500)
    ap.add_argument("--minutes", type=float, default=20)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default=str(ROOT / "models" / "crnn_poc.pt"))
    a = ap.parse_args()

    import torch
    from ocrbench.ocr.crnn import CHARSET, build_model, greedy_decode

    torch.manual_seed(a.seed)
    torch.set_num_threads(a.workers)
    t0 = time.time()
    seeds = [a.seed * 1_000_000 + i for i in range(a.cards)]
    with Pool(a.workers) as p:
        data = [c for card in p.imap_unordered(make_card, seeds, chunksize=8) for c in card]
    gen_s = time.time() - t0
    rng = random.Random(a.seed)
    rng.shuffle(data)
    n_val = max(200, len(data) // 30)
    val, train = data[:n_val], data[n_val:]
    print(f"{len(train)} train / {len(val)} val crops from {a.cards} synthetic cards in {gen_s:.0f}s", flush=True)

    cidx = {c: i + 1 for i, c in enumerate(CHARSET)}

    def batches(items, bs, shuffle):
        items = sorted(items, key=lambda it: it[0].shape[1])
        groups = [items[i:i + bs] for i in range(0, len(items), bs)]
        if shuffle:
            rng.shuffle(groups)
        for g in groups:
            w = max(it[0].shape[1] for it in g)
            x = np.ones((len(g), 1, 32, w), np.float32)
            for k, (im, _) in enumerate(g):
                x[k, 0, :, :im.shape[1]] = im / 255.0
            tg = [cidx[ch] for _, t in g for ch in t]
            yield torch.from_numpy(x), torch.tensor(tg), torch.tensor([len(t) for _, t in g]), [t for _, t in g]

    model = build_model()
    save = _saver(a, len(train))
    opt = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-4)
    ctc = torch.nn.CTCLoss(blank=0, zero_infinity=True)
    deadline = t0 + a.minutes * 60
    log, epoch, step = [], 0, 0
    steps_per_epoch = math.ceil(len(train) / 64)
    while time.time() < deadline:
        epoch += 1
        model.train()
        tot = 0.0
        for x, tg, tl, _ in batches(train, 64, True):
            frac = min(1.0, (time.time() - t0) / (deadline - t0))
            for g in opt.param_groups:
                g["lr"] = 2e-3 * 0.5 * (1 + math.cos(math.pi * frac))
            lp = model(x).log_softmax(-1).permute(1, 0, 2)
            il = torch.full((x.shape[0],), lp.shape[0], dtype=torch.long)
            loss = ctc(lp, tg, il, tl)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            tot += loss.item()
            step += 1
            if time.time() > deadline:
                break
        model.eval()
        ok = n = 0
        with torch.inference_mode():
            for x, _, _, texts in batches(val, 128, False):
                for (p, _), t in zip(greedy_decode(model(x)), texts):
                    ok += p == t
                    n += 1
        rec = {"epoch": epoch, "loss": tot / steps_per_epoch, "synthetic_val_exact": ok / n, "elapsed_s": time.time() - t0}
        log.append(rec)
        print(json.dumps(rec), flush=True)
        save(model, log)   # every epoch, so a stopped run still leaves a usable model

    print(f"saved {a.out}")


def _saver(a, n_train):
    import torch

    def save(model, log):
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        meta = {"trained": time.strftime("%Y-%m-%d %H:%M"), "cards": a.cards, "train_crops": n_train,
                "seed": a.seed, "params": sum(p.numel() for p in model.parameters()), "log": log,
                "source": "simulated (synthetic renders, random strings); no physical data"}
        tmp = out.with_suffix(".tmp")
        torch.save({"state_dict": model.state_dict(), "meta": meta}, tmp)
        tmp.replace(out)
        out.with_suffix(".json").write_text(json.dumps(meta, indent=1))
    return save


if __name__ == "__main__":
    main()
