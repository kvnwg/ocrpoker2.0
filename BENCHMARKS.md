# BENCHMARKS.md

**Physical results are preliminary and come only from Pilot-0** (controlled fixtures on a MacBook Air screen, one iPhone, one session; section below). They are not GGPoker accuracy. No Testing Hub result exists. The sections after it are **simulated** (software-degraded synthetic frames, this repository) or **secondhand** (reported elsewhere, not reproduced); simulated numbers do not predict iPhone or GGPoker accuracy.

All intervals: 95% percentile bootstrap over 12 fixture clusters (dev fixtures 0-11; ladder runs 6 fixtures). Overlapping intervals mean a difference is not established. Machine: Linux x86, 2 vCPU (not the M3). Full reports, per-condition tables and calibration comparisons: `results/runs/<run>/REPORT.md`, `CALIBRATION.md`; cross-run table: `results/COMPARE.md`. All numbers were recomputed independently from the stored predictions (RESEARCH_LOG E010).

## Physical, Pilot-0 (physical-controlled-fixture, training split, preliminary)

Source: `A-pilot-0`, iPhone 18 Pro, MacBook Air screen, tripod, room light, AE/AF locked. Full-resolution HEIC originals, run on the Mac. One photo per card per condition, so per-condition photo numbers are observations, not estimates. Details: RESEARCH_LOG E013-E020.

Photos, all 25, all fields, full pipeline (`results/A-PILOT-0_COMPARE.md`):

| engine | exact | reference exact | missing | AUROC | crop p50 ms |
|---|---|---|---|---|---|
| `tesseract` | 91.2% [83.0, 97.1] | 99.4% | 1.7% | 0.97 | 60 |
| `tesseract+wl` | 89.4% [81.8, 94.8] | 95.9% | 3.4% | 0.97 | 61 |
| `applevision` | 87.1% [82.0, 91.9] | 87.3% | 7.3% | 0.52 | 14 |
| `rapidocr-rec` | 77.4% [70.1, 84.0] | 88.6% | 6.0% | 0.62 | 5 |

Top three overlap: no ranking established. Apple Vision reads the smallest text but misses single-character ranks; Tesseract is the only one whose confidence is useful.

Ladder, smallest em from which every size read correctly (40 cm has 3 cards, others 1):

| engine | 40 cm | 70 cm | 110 cm | 40 cm, 30 deg | 40 cm, 45 deg |
|---|---|---|---|---|---|
| `tesseract` | 17 | 12 | 24 | 29 (soft frame) | 20 |
| `applevision` | 8 | 10 | 12 | 14 | 10 |

Video (`IMG_2334.MOV`, block A setup, 1080p30 HDR/HLG, 5 frames per card from the steady middle of each 4 s window, 45 frames, 9 fixture clusters), full pipeline, enhance `basic`:

| engine | decode | table exact | difference hlg-sdr minus opencv | ladder, reliable from |
|---|---|---|---|---|
| `tesseract` | opencv (default) | 88.9% [85.4, 92.8] | | none |
| `tesseract` | hlg-sdr | 98.7% [97.4, 99.6] | +9.8 [+6.5, +13.3] | em 29 (15 camera px) |
| `tesseract+wl` | opencv / hlg-sdr | 87.6% / 98.1% | +10.6 [+5.4, +15.0] | none / em 29 |
| `rapidocr-rec` | opencv / hlg-sdr | 78.0% / 88.3% | +10.4 [+6.7, +14.3] | none / none |

Video (hlg-sdr) vs the 40 cm photos, paired by card (`results/A-PILOT-0_VIDEO-HLG-SDR_VS_PHOTO.md`), tesseract: table 98.7% vs 96.3%, +2.4 [-2.2, +7.0] (not established); ladder 64.3% vs 90.0%, -25.7 [-30.0, -22.0]. 1080p video holds up on table-size text and loses small text. Apple Vision on video: run invalid (engine stopped returning text mid-run, E020), rerun pending.

Contrast filters on the same video (difference vs `basic`, all fields, points, hlg-sdr decode): tesseract `stretch` +0.6 [-0.1, +1.4], `clahe` -3.1 [-9.0, +0.8], `otsu` -8.2 [-14.1, -2.8], `none` -5.4 [-7.5, -3.4]; rapidocr-rec `none` +8.6 [+4.4, +13.4] (also +10.0 with the opencv decode), others not better. Training-split exploration; no default changed.

## Simulated, table cards, 22 degradation conditions (v1 pipeline, enhance `basic`, grammar `fixture-v1`)

| Engine | exact, full pipeline | complete record | missing | conf. incorrect | confidence AUROC | digital reference exact | camera loss (pts) | localization loss (pts) | crop p50/p95/p99 ms |
|---|---|---|---|---|---|---|---|---|---|
| `tesseract` (no hints) | 85.4% [83.6, 86.8] | 36.0% [24.6, 46.6] | 5.5% | 2.86% | 0.92 | 98.1% [96.3, 99.5] | +13.5 [+12.5, +14.3] | -0.8 [-1.3, -0.2] | 71 / 89 / 109 |
| `tesseract+wl` (v0 whitelists) | 85.3% [83.9, 86.7] | 29.2% [17.8, 40.5] | 8.2% | 1.24% | 0.94 | 97.7% [95.8, 99.1] | +13.3 [+11.7, +15.0] | -0.9 [-1.5, -0.3] | 71 / 89 / 114 |
| `rapidocr-rec` | 85.6% [82.1, 88.8] | 11.7% [3.0, 24.2] | 6.8% | 2.13% | 0.56 | 89.4% [84.7, 93.5] | +3.5 [+0.9, +5.8] | +0.2 [-0.6, +1.1] | 11 / 12 / 15 |

Digital reference by field kind (clean crops, no camera): `tesseract` amounts 100%, names 94.4%, ranks 100%; `tesseract+wl` 100%, 98.6%, 93.3%; `rapidocr-rec` 100%, 91.7%, 71.7%.

Read with care:
- Overall exact match is indistinguishable across the three. They fail in different places: Tesseract loses mostly to the (simulated) camera, RapidOCR-rec mostly to its own recognizer.
- Whitelists help Tesseract on names and hurt it on single-glyph card ranks, so per-kind routing is worth testing on physical data.
- "Localization loss" near zero is by construction (fiducials). Its small negative values come from simulated moire interacting with resampling phase: the true-geometry mode is not an upper bound when aliasing is simulated (RESEARCH_LOG E009). It says nothing about the Testing Hub.

## Simulated, small-text ladder (6 cards x 10 conditions)

| Engine | exact, full pipeline | digital reference exact | camera loss (pts) |
|---|---|---|---|
| `tesseract+wl` | 47.8% [46.1, 49.5] | 96.7% [93.3, 99.2] | +49.3 [+45.0, +52.7] |
| `rapidocr-rec` | 57.3% [55.4, 59.4] | 90.8% [86.7, 94.2] | +33.6 [+30.6, +36.3] |

Size at which the simulated camera stops limiting (full pipeline within 10 points of the digital reference at that size and all larger sizes), as digit height in camera pixels:

| Condition | `tesseract+wl` | `rapidocr-rec` |
|---|---|---|
| clean (scale 0.75) | 6.6 px | 9.3 px |
| scale 0.5 / 0.35 / 0.25 | 8.7 / 7.4 / 7.7 px | 8.7 / 7.4 / 7.7 px |
| tilt 30 / 45 | 8.9 / 11.7 px | 7.3 / 14.1 px |
| blur sigma 1 / 2 | 13.1 / 23.0 px | 10.9 / 15.9 px |
| blur sigma 3.5 | not reached | not reached |

Hypothesis for Pilot-0, not a finding: sharp digits need roughly 7 to 9 camera pixels of height; tilt and blur raise that. With 12 reads per cell, each cell's resolution is about 8 points.

## Simulated, confidence calibration (grouped cross-fitting, out of fold; target 99% accepted accuracy)

| Engine | method | ECE | Brier change vs raw (x1e-3) | AUROC | coverage at target | accepted accuracy |
|---|---|---|---|---|---|---|
| `tesseract` | raw | 0.049 | 0 | 0.920 | 56.6% [53.1, 60.1] | 99.1% |
| `tesseract` | isotonic per kind | 0.022 | -5.7 [-9.7, -2.3] | 0.919 | 65.0% [62.8, 67.7] | 99.1% |
| `tesseract` | logistic (conf, validity, kind) | 0.037 | +1.5 [-0.7, +3.4] | 0.916 | 66.7% [64.6, 69.1] | 99.0% |
| `rapidocr-rec` | raw | 0.212 | 0 | 0.555 | 0.2% [0.0, 0.4] | 88.9% |
| `rapidocr-rec` | isotonic per kind | 0.013 | -90.8 [-100.0, -80.0] | 0.853 | 60.1% [58.1, 62.2] | 98.5% |
| `rapidocr-rec` | logistic (conf, validity, kind) | 0.011 | -97.1 [-105.6, -87.9] | 0.890 | 66.1% [64.0, 68.4] | 98.5% |

All seven methods per run are in each `CALIBRATION.md`. No method is selected: the choice is made on physical train/val sessions.

## Simulated, v0 goldens (frozen, reproduced exactly by the v1 metrics and pipeline)
| Run | exact | complete record |
|---|---|---|
| `dev_tesseract_basic` (= `tesseract+wl`) | 85.3% [83.9, 86.7] | 29.2% [17.8, 40.5] |
| `dev_rapidocrrec_basic` | 85.6% [82.1, 88.8] | 11.7% [3.0, 24.2] |

## Secondhand prior results (not reproduced; different data and metrics; not comparable to the tables above)
| Study | Condition | Result |
|---|---|---|
| PokerScribe, Apple Vision, physical iPhone, generic tokens | three uncontrolled runs | 63.6-72.1% correct, 13.2-24.1% missing; confidence separated correct (0.95-0.96) from wrong (0.89-0.90) poorly |
| OCRpoker synthetic, 8 interface families | clean / degraded + true geometry / degraded + detected geometry | Tesseract 83.4 / 21.4 / 3.7%; RapidOCR 67.9 / 17.6 / 5.3% |
