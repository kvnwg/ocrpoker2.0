# v1_sim_dev_ladder_rapidocr-rec

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

- Engines: `rapidocr-rec` 1.2.3; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 6 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 2 CPUs, 8.4 GB. Commit `d8cd0f9a705ae12b3b6573a4e5dd499a06afc679` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 60 | 1200 | 57.3% [55.4, 59.4] | 74.9% | 0.0% [0.0, 0.0] | 13.0% | 77.5% | 74.0% | 2.17% |
| camera, true geometry | 60 | 1200 | 57.2% [54.5, 59.9] | 75.0% | 0.0% [0.0, 0.0] | 13.0% | 77.8% | 73.6% | 2.25% |
| digital reference | 60 | 1200 | 90.8% [86.7, 94.2] | 98.8% | 0.0% [0.0, 0.0] | 0.0% | 100.0% | 90.8% | 2.50% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera (reference to true-geometry camera frame) | +33.6 [+30.6, +36.3] | +0.0 [+0.0, +0.0] |
| localization and identification (true to estimated geometry) | -0.1 [-1.3, +1.0] | +0.0 [+0.0, +0.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| clean | clean | 78.3% [73.3, 83.3] | 80.8% | 90.8% | +10.0 [+7.5, +12.5] | +2.5 [+0.8, +4.2] | 0.0% | 4.2% | 0.0% |
| tilt | tilt15 | 79.2% [76.7, 81.7] | 80.0% | 90.8% | +10.8 [+8.3, +13.3] | +0.8 [-4.2, +4.2] | 0.0% | 3.3% | 0.0% |
| tilt | tilt30 | 72.5% [68.3, 77.5] | 71.7% | 90.8% | +19.2 [+15.0, +23.3] | -0.8 [-3.3, +1.7] | 0.0% | 2.5% | 0.0% |
| tilt | tilt45 | 55.8% [52.5, 60.0] | 53.3% | 90.8% | +37.5 [+32.5, +42.5] | -2.5 [-4.2, -0.8] | 0.8% | 0.8% | 0.0% |
| blur | blur1.0 | 73.3% [66.7, 80.0] | 75.0% | 90.8% | +15.8 [+10.0, +22.5] | +1.7 [+0.0, +3.3] | 0.8% | 0.0% | 0.0% |
| blur | blur2.0 | 53.3% [50.8, 56.7] | 51.7% | 90.8% | +39.2 [+35.0, +42.5] | -1.7 [-4.2, +1.7] | 23.3% | 0.8% | 0.0% |
| blur | blur3.5 | 28.3% [24.2, 31.7] | 29.2% | 90.8% | +61.7 [+55.8, +67.5] | +0.8 [-3.3, +5.8] | 55.0% | 1.7% | 0.0% |
| smallscale | scale0.5 | 63.3% [58.3, 68.3] | 65.0% | 90.8% | +25.8 [+21.7, +30.0] | +1.7 [-3.3, +7.5] | 0.0% | 4.2% | 0.0% |
| smallscale | scale0.35 | 43.3% [40.8, 46.7] | 42.5% | 90.8% | +48.3 [+44.2, +52.5] | -0.8 [-2.5, +0.0] | 15.0% | 1.7% | 0.0% |
| smallscale | scale0.25 | 25.8% [20.8, 30.8] | 23.3% | 90.8% | +67.5 [+61.7, +74.2] | -2.5 [-4.2, -0.8] | 35.0% | 2.5% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 600 | 60.5% | 76.9% |
| full pipeline | name | 600 | 54.2% | 72.8% |
| camera, true geometry | amount | 600 | 62.0% | 77.1% |
| camera, true geometry | name | 600 | 52.5% | 72.8% |
| digital reference | amount | 600 | 91.7% | 99.0% |
| digital reference | name | 600 | 90.0% | 98.5% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 0.623

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 3.6 | 120 | 5.0% | 36.7% | 58.3% |
| 10 | 4.5 | 120 | 19.2% | 33.3% | 91.7% |
| 12 | 5.4 | 120 | 30.8% | 23.3% | 83.3% |
| 14 | 6.4 | 120 | 35.0% | 15.8% | 83.3% |
| 17 | 7.7 | 120 | 58.3% | 15.0% | 100.0% |
| 20 | 9.1 | 120 | 64.2% | 5.0% | 91.7% |
| 24 | 10.9 | 120 | 75.0% | 0.8% | 100.0% |
| 29 | 13.2 | 120 | 92.5% | 0.0% | 100.0% |
| 35 | 15.9 | 120 | 95.8% | 0.0% | 100.0% |
| 42 | 19.1 | 120 | 97.5% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clean | 0.750 | 29 | 17 | 9.3 | 2/12 | 8/12 | 8/12 | 8/12 | 11/12 | 10/12 | 11/12 | 12/12 | 12/12 | 12/12 |
| tilt15 | 0.743 | 29 | 17 | 9.2 | 4/12 | 7/12 | 8/12 | 8/12 | 11/12 | 10/12 | 11/12 | 12/12 | 12/12 | 12/12 |
| tilt30 | 0.719 | 29 | 14 | 7.3 | 0/12 | 4/12 | 6/12 | 9/12 | 11/12 | 10/12 | 11/12 | 12/12 | 12/12 | 12/12 |
| tilt45 | 0.667 | 29 | 29 | 14.1 | 0/12 | 0/12 | 2/12 | 2/12 | 8/12 | 9/12 | 10/12 | 12/12 | 12/12 | 12/12 |
| blur1.0 | 0.750 | 29 | 20 | 10.9 | 0/12 | 4/12 | 9/12 | 7/12 | 10/12 | 11/12 | 11/12 | 12/12 | 12/12 | 12/12 |
| blur2.0 | 0.750 | 29 | 29 | 15.9 | 0/12 | 0/12 | 0/12 | 1/12 | 7/12 | 11/12 | 9/12 | 12/12 | 12/12 | 12/12 |
| blur3.5 | 0.750 | none | none | n/a | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 4/12 | 10/12 | 10/12 | 10/12 |
| scale0.5 | 0.500 | 29 | 24 | 8.7 | 0/12 | 0/12 | 4/12 | 7/12 | 9/12 | 9/12 | 11/12 | 12/12 | 12/12 | 12/12 |
| scale0.35 | 0.350 | 42 | 29 | 7.4 | 0/12 | 0/12 | 0/12 | 0/12 | 3/12 | 7/12 | 7/12 | 12/12 | 11/12 | 12/12 |
| scale0.25 | 0.250 | none | 42 | 7.7 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 5/12 | 5/12 | 10/12 | 11/12 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.928; ECE: 0.170; mean confidence correct 0.813 vs wrong 0.578
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 65.9% ; t=0.5: coverage 89.1%, accuracy 74.0% ; t=0.7: coverage 75.3%, accuracy 86.1% ; t=0.8: coverage 45.0%, accuracy 94.5% ; t=0.9: coverage 0.0%, accuracy n/a ; t=0.95: coverage 0.0%, accuracy n/a

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 10 / 12 / 14; per frame: 220 / 248 / 276
- Peak RSS (process tree, sampled): 290 MB; largest child: nan MB; CPU 1.11 core-equivalents; wall 27s; GPU not used
- rapidocr-rec load 0.07s +50 MB

> SIMULATED camera degradations. Not physical-camera accuracy and not GGPoker accuracy. Latency and memory are for the machine in env, not the target M3.
