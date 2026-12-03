# v1_sim_dev_ladder_tesseract-wl

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

- Engines: `tesseract+wl` 5.3.4; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 6 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 2 CPUs, 8.4 GB. Commit `d8cd0f9a705ae12b3b6573a4e5dd499a06afc679` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 60 | 1200 | 47.8% [46.1, 49.5] | 63.4% | 0.0% [0.0, 0.0] | 21.9% | 50.8% | 89.8% | 1.50% |
| camera, true geometry | 60 | 1200 | 47.3% [44.8, 49.5] | 63.4% | 0.0% [0.0, 0.0] | 21.4% | 50.1% | 88.0% | 1.50% |
| digital reference | 60 | 1200 | 96.7% [93.3, 99.2] | 99.6% | 50.0% [16.7, 83.3] | 0.0% | 99.2% | 97.5% | 1.67% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera (reference to true-geometry camera frame) | +49.3 [+45.0, +52.7] | +50.0 [+16.7, +83.3] |
| localization and identification (true to estimated geometry) | -0.5 [-1.4, +0.5] | +0.0 [+0.0, +0.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| clean | clean | 85.0% [80.8, 90.0] | 82.5% | 96.7% | +14.2 [+9.2, +18.3] | -2.5 [-4.2, -0.8] | 0.0% | 2.5% | 0.0% |
| tilt | tilt15 | 81.7% [77.5, 85.8] | 77.5% | 96.7% | +19.2 [+12.5, +25.0] | -4.2 [-6.7, -1.7] | 0.0% | 0.8% | 0.0% |
| tilt | tilt30 | 72.5% [69.2, 76.7] | 72.5% | 96.7% | +24.2 [+18.3, +29.2] | +0.0 [-4.2, +3.3] | 0.8% | 0.8% | 0.0% |
| tilt | tilt45 | 48.3% [45.8, 51.7] | 48.3% | 96.7% | +48.3 [+44.2, +53.3] | +0.0 [-5.0, +5.0] | 4.2% | 1.7% | 0.0% |
| blur | blur1.0 | 51.7% [47.5, 55.8] | 54.2% | 96.7% | +42.5 [+36.7, +46.7] | +2.5 [+0.8, +4.2] | 28.3% | 2.5% | 0.0% |
| blur | blur2.0 | 23.3% [18.3, 27.5] | 23.3% | 96.7% | +73.3 [+68.3, +78.3] | +0.0 [-3.3, +3.3] | 58.3% | 0.8% | 0.0% |
| blur | blur3.5 | 1.7% [0.0, 3.3] | 0.8% | 96.7% | +95.8 [+92.5, +99.2] | -0.8 [-2.5, +0.0] | 85.8% | 0.0% | 0.0% |
| smallscale | scale0.5 | 55.8% [50.0, 61.7] | 59.2% | 96.7% | +37.5 [+30.0, +44.2] | +3.3 [+1.7, +5.0] | 2.5% | 1.7% | 0.0% |
| smallscale | scale0.35 | 38.3% [35.0, 40.0] | 38.3% | 96.7% | +58.3 [+56.7, +60.0] | +0.0 [-3.3, +3.3] | 13.3% | 0.8% | 0.0% |
| smallscale | scale0.25 | 20.0% [15.0, 25.0] | 16.7% | 96.7% | +80.0 [+75.0, +85.0] | -3.3 [-6.7, +0.0] | 25.8% | 3.3% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 600 | 49.7% | 62.9% |
| full pipeline | name | 600 | 46.0% | 63.9% |
| camera, true geometry | amount | 600 | 48.8% | 63.1% |
| camera, true geometry | name | 600 | 45.8% | 63.8% |
| digital reference | amount | 600 | 98.3% | 99.8% |
| digital reference | name | 600 | 95.0% | 99.4% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 0.623

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 3.6 | 120 | 3.3% | 46.7% | 83.3% |
| 10 | 4.5 | 120 | 15.8% | 37.5% | 100.0% |
| 12 | 5.4 | 120 | 25.8% | 30.8% | 100.0% |
| 14 | 6.4 | 120 | 30.0% | 28.3% | 100.0% |
| 17 | 7.7 | 120 | 47.5% | 22.5% | 100.0% |
| 20 | 9.1 | 120 | 52.5% | 17.5% | 100.0% |
| 24 | 10.9 | 120 | 63.3% | 13.3% | 100.0% |
| 29 | 13.2 | 120 | 80.8% | 10.8% | 100.0% |
| 35 | 15.9 | 120 | 82.5% | 5.8% | 100.0% |
| 42 | 19.1 | 120 | 76.7% | 5.8% | 83.3% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clean | 0.750 | none | 12 | 6.6 | 3/12 | 9/12 | 11/12 | 11/12 | 12/12 | 12/12 | 12/12 | 11/12 | 11/12 | 10/12 |
| tilt15 | 0.743 | none | 12 | 6.5 | 1/12 | 7/12 | 12/12 | 11/12 | 12/12 | 11/12 | 11/12 | 11/12 | 12/12 | 10/12 |
| tilt30 | 0.719 | none | 17 | 8.9 | 0/12 | 3/12 | 7/12 | 10/12 | 11/12 | 11/12 | 12/12 | 12/12 | 11/12 | 10/12 |
| tilt45 | 0.667 | none | 24 | 11.7 | 0/12 | 0/12 | 0/12 | 1/12 | 5/12 | 6/12 | 12/12 | 12/12 | 12/12 | 10/12 |
| blur1.0 | 0.750 | none | 24 | 13.1 | 0/12 | 0/12 | 0/12 | 0/12 | 8/12 | 9/12 | 11/12 | 12/12 | 12/12 | 10/12 |
| blur2.0 | 0.750 | none | 42 | 23.0 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 9/12 | 10/12 | 9/12 |
| blur3.5 | 0.750 | none | none | n/a | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 2/12 |
| scale0.5 | 0.500 | none | 24 | 8.7 | 0/12 | 0/12 | 1/12 | 3/12 | 9/12 | 10/12 | 11/12 | 12/12 | 12/12 | 9/12 |
| scale0.35 | 0.350 | none | 29 | 7.4 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 4/12 | 7/12 | 12/12 | 12/12 | 11/12 |
| scale0.25 | 0.250 | none | 42 | 7.7 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 6/12 | 7/12 | 11/12 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.965; ECE: 0.067; mean confidence correct 0.865 vs wrong 0.205
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 61.3% ; t=0.5: coverage 65.0%, accuracy 89.8% ; t=0.7: coverage 59.2%, accuracy 93.2% ; t=0.8: coverage 54.5%, accuracy 96.5% ; t=0.9: coverage 41.4%, accuracy 99.2% ; t=0.95: coverage 22.7%, accuracy 100.0%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 70 / 85 / 104; per frame: 1457 / 1555 / 1605
- Peak RSS (process tree, sampled): 507 MB; largest child: 248 MB; CPU 1.06 core-equivalents; wall 184s; GPU not used
- tesseract+wl load 0.00s +0 MB

> SIMULATED camera degradations. Not physical-camera accuracy and not GGPoker accuracy. Latency and memory are for the machine in env, not the target M3.
