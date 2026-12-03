# v1_sim_dev_tesseract-wl

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

- Engines: `tesseract+wl` 5.3.4; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 12 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 2 CPUs, 8.4 GB. Commit `d8cd0f9a705ae12b3b6573a4e5dd499a06afc679` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 264 | 4752 | 85.3% [83.9, 86.7] | 91.3% | 29.2% [17.8, 40.5] | 8.2% | 85.2% | 96.7% | 1.24% |
| camera, true geometry | 264 | 4752 | 84.4% [82.9, 85.9] | 91.0% | 30.7% [17.8, 43.2] | 8.8% | 84.3% | 96.7% | 1.14% |
| digital reference | 264 | 4752 | 97.7% [95.8, 99.1] | 99.6% | 58.3% [25.0, 83.3] | 1.9% | 96.8% | 99.5% | 0.46% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera (reference to true-geometry camera frame) | +13.3 [+11.7, +15.0] | +27.7 [+6.1, +49.6] |
| localization and identification (true to estimated geometry) | -0.9 [-1.5, -0.3] | +1.5 [-3.4, +6.1] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| clean | clean | 96.8% [94.4, 98.6] | 97.7% | 97.7% | +0.0 [-1.4, +1.4] | +0.9 [-1.4, +3.2] | 1.9% | 0.5% | 0.0% |
| tilt | tilt15 | 96.3% [93.5, 98.6] | 95.4% | 97.7% | +2.3 [+0.5, +4.6] | -0.9 [-3.7, +1.9] | 2.3% | 1.4% | 0.0% |
| tilt | tilt30 | 95.4% [93.1, 97.2] | 96.8% | 97.7% | +0.9 [-0.9, +2.8] | +1.4 [-0.9, +3.7] | 1.9% | 0.9% | 0.0% |
| tilt | tilt45 | 94.4% [91.2, 97.2] | 95.4% | 97.7% | +2.3 [+0.0, +4.6] | +0.9 [-1.9, +4.2] | 3.7% | 0.0% | 0.0% |
| glare | glare0.3 | 96.8% [94.4, 98.6] | 97.7% | 97.7% | +0.0 [-1.9, +1.9] | +0.9 [-1.4, +2.8] | 1.9% | 0.9% | 0.0% |
| glare | glare0.6 | 89.4% [85.2, 93.5] | 88.9% | 97.7% | +8.8 [+4.2, +13.9] | -0.5 [-3.7, +2.3] | 4.6% | 1.4% | 0.0% |
| glare | glare1.0 | 79.2% [73.1, 84.7] | 79.2% | 97.7% | +18.5 [+13.0, +24.5] | +0.0 [-2.3, +2.3] | 10.2% | 1.4% | 0.0% |
| moire | moire0.3 | 88.4% [85.2, 91.7] | 90.3% | 97.7% | +7.4 [+4.2, +11.1] | +1.9 [-1.9, +5.1] | 3.7% | 0.9% | 0.0% |
| moire | moire0.6 | 85.6% [82.4, 88.4] | 79.6% | 97.7% | +18.1 [+10.2, +28.3] | -6.0 [-17.1, +2.8] | 4.2% | 1.9% | 0.0% |
| moire | moire1.0 | 48.6% [37.5, 59.7] | 38.0% | 97.7% | +59.7 [+47.2, +73.6] | -10.6 [-15.7, -3.7] | 28.7% | 2.8% | 0.0% |
| blur | blur1.0 | 98.6% [97.2, 99.5] | 98.1% | 97.7% | -0.5 [-1.9, +0.9] | -0.5 [-1.9, +0.9] | 0.9% | 0.0% | 0.0% |
| blur | blur2.0 | 79.2% [74.1, 83.8] | 79.6% | 97.7% | +18.1 [+13.0, +23.6] | +0.5 [-3.2, +4.6] | 13.9% | 1.4% | 0.0% |
| blur | blur3.5 | 11.6% [7.9, 15.3] | 10.2% | 97.7% | +87.5 [+83.8, +91.2] | -1.4 [-3.2, +0.5] | 75.0% | 0.0% | 0.0% |
| exposure | ev-2.0 | 95.8% [93.1, 98.1] | 95.4% | 97.7% | +2.3 [+0.9, +4.2] | -0.5 [-2.3, +1.4] | 2.3% | 1.4% | 0.0% |
| exposure | ev-1.0 | 96.3% [94.4, 98.1] | 95.4% | 97.7% | +2.3 [+0.9, +3.7] | -0.9 [-2.8, +0.9] | 2.3% | 0.9% | 0.0% |
| exposure | ev+1.0 | 97.7% [96.3, 99.1] | 98.6% | 97.7% | -0.9 [-2.3, +0.0] | +0.9 [-0.9, +2.8] | 1.4% | 0.0% | 0.0% |
| jpeg | jpeg60 | 93.1% [89.8, 95.8] | 92.6% | 97.7% | +5.1 [+3.2, +6.9] | -0.5 [-2.8, +1.9] | 5.1% | 1.4% | 0.0% |
| jpeg | jpeg30 | 94.0% [90.3, 97.2] | 94.9% | 97.7% | +2.8 [+0.0, +5.6] | +0.9 [-1.9, +4.6] | 2.3% | 0.9% | 0.0% |
| jpeg | jpeg10 | 95.8% [94.0, 97.7] | 94.4% | 97.7% | +3.2 [+0.9, +5.6] | -1.4 [-3.2, +0.5] | 3.2% | 0.9% | 0.0% |
| smallscale | scale0.5 | 96.3% [93.5, 99.1] | 97.2% | 97.7% | +0.5 [-2.3, +3.2] | +0.9 [+0.0, +2.3] | 2.8% | 0.0% | 0.0% |
| smallscale | scale0.35 | 92.6% [89.8, 95.4] | 90.3% | 97.7% | +7.4 [+5.1, +9.7] | -2.3 [-5.1, +0.9] | 2.8% | 1.9% | 0.0% |
| smallscale | scale0.25 | 54.6% [50.0, 59.7] | 50.5% | 97.7% | +47.2 [+42.6, +52.3] | -4.2 [-6.9, -1.9] | 5.1% | 6.5% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 1848 | 86.1% | 91.4% |
| full pipeline | name | 1584 | 84.8% | 92.0% |
| full pipeline | rank | 1320 | 84.7% | 85.7% |
| camera, true geometry | amount | 1848 | 85.9% | 91.0% |
| camera, true geometry | name | 1584 | 83.9% | 91.8% |
| camera, true geometry | rank | 1320 | 82.7% | 83.9% |
| digital reference | amount | 1848 | 100.0% | 100.0% |
| digital reference | name | 1584 | 98.6% | 99.8% |
| digital reference | rank | 1320 | 93.3% | 93.9% |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.941; ECE: 0.064; mean confidence correct 0.906 vs wrong 0.392
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 92.9% ; t=0.5: coverage 92.8%, accuracy 96.7% ; t=0.7: coverage 90.4%, accuracy 97.8% ; t=0.8: coverage 88.1%, accuracy 98.5% ; t=0.9: coverage 80.8%, accuracy 99.3% ; t=0.95: coverage 61.2%, accuracy 99.7%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 71 / 89 / 114; per frame: 1347 / 1500 / 1558
- Peak RSS (process tree, sampled): 708 MB; largest child: 347 MB; CPU 1.07 core-equivalents; wall 727s; GPU not used
- tesseract+wl load 0.00s +0 MB

> SIMULATED camera degradations. Not physical-camera accuracy and not GGPoker accuracy. Latency and memory are for the machine in env, not the target M3.
