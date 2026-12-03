# v1_sim_dev_rapidocr-rec

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

- Engines: `rapidocr-rec` 1.2.3; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 12 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 2 CPUs, 8.4 GB. Commit `d8cd0f9a705ae12b3b6573a4e5dd499a06afc679` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 264 | 4752 | 85.6% [82.1, 88.8] | 96.7% | 11.7% [3.0, 24.2] | 6.8% | 74.4% | 90.4% | 2.13% |
| camera, true geometry | 264 | 4752 | 85.8% [81.8, 89.2] | 96.5% | 15.9% [4.9, 29.5] | 6.0% | 74.2% | 89.8% | 2.65% |
| digital reference | 264 | 4752 | 89.4% [84.7, 93.5] | 98.1% | 16.7% [0.0, 41.7] | 7.9% | 75.0% | 96.3% | 1.85% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera (reference to true-geometry camera frame) | +3.5 [+0.9, +5.8] | +0.8 [-9.5, +12.9] |
| localization and identification (true to estimated geometry) | +0.2 [-0.6, +1.1] | +4.2 [-0.4, +11.4] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| clean | clean | 86.6% [82.4, 90.7] | 88.9% | 89.4% | +0.5 [-0.9, +1.9] | +2.3 [+0.5, +4.2] | 9.3% | 2.8% | 0.0% |
| tilt | tilt15 | 88.0% [83.3, 92.1] | 88.9% | 89.4% | +0.5 [-0.9, +1.9] | +0.9 [-1.4, +2.8] | 9.7% | 1.4% | 0.0% |
| tilt | tilt30 | 88.4% [84.3, 92.1] | 88.4% | 89.4% | +0.9 [-0.9, +3.2] | +0.0 [-1.9, +1.9] | 8.8% | 1.9% | 0.0% |
| tilt | tilt45 | 89.8% [85.2, 94.0] | 89.8% | 89.4% | -0.5 [-2.3, +1.4] | +0.0 [-1.9, +1.9] | 7.4% | 1.9% | 0.0% |
| glare | glare0.3 | 88.9% [84.7, 92.6] | 89.8% | 89.4% | -0.5 [-1.4, +0.0] | +0.9 [-0.5, +2.8] | 9.3% | 0.5% | 0.0% |
| glare | glare0.6 | 88.9% [84.3, 93.1] | 90.3% | 89.4% | -0.9 [-2.8, +0.9] | +1.4 [+0.0, +2.8] | 9.3% | 0.9% | 0.0% |
| glare | glare1.0 | 78.2% [73.1, 83.3] | 79.6% | 89.4% | +9.7 [+7.4, +11.6] | +1.4 [+0.0, +2.8] | 13.0% | 1.4% | 0.0% |
| moire | moire0.3 | 87.0% [79.6, 93.5] | 81.5% | 89.4% | +7.9 [-2.3, +19.0] | -5.6 [-9.3, -1.9] | 3.2% | 2.8% | 0.0% |
| moire | moire0.6 | 76.4% [68.5, 83.8] | 75.0% | 89.4% | +14.4 [+3.7, +25.0] | -1.4 [-8.3, +3.7] | 2.3% | 3.2% | 0.0% |
| moire | moire1.0 | 56.0% [43.5, 67.1] | 50.0% | 89.4% | +39.4 [+27.3, +51.4] | -6.0 [-12.0, +0.0] | 6.5% | 1.9% | 0.0% |
| blur | blur1.0 | 90.7% [86.1, 94.9] | 91.7% | 89.4% | -2.3 [-4.6, +0.0] | +0.9 [-0.9, +2.8] | 5.6% | 2.8% | 0.0% |
| blur | blur2.0 | 94.4% [91.2, 97.2] | 94.0% | 89.4% | -4.6 [-8.8, -1.4] | -0.5 [-1.4, +0.0] | 3.2% | 0.9% | 0.0% |
| blur | blur3.5 | 79.6% [75.9, 82.9] | 80.1% | 89.4% | +9.3 [+4.2, +13.9] | +0.5 [-1.4, +2.3] | 5.1% | 2.3% | 0.0% |
| exposure | ev-2.0 | 95.8% [93.5, 98.1] | 96.8% | 89.4% | -7.4 [-10.6, -4.2] | +0.9 [+0.0, +2.3] | 1.9% | 1.9% | 0.0% |
| exposure | ev-1.0 | 88.9% [84.3, 93.1] | 89.4% | 89.4% | +0.0 [-1.4, +1.4] | +0.5 [-1.9, +2.8] | 8.8% | 0.9% | 0.0% |
| exposure | ev+1.0 | 88.0% [83.3, 92.1] | 89.8% | 89.4% | -0.5 [-2.3, +0.9] | +1.9 [+0.0, +3.7] | 9.3% | 1.4% | 0.0% |
| jpeg | jpeg60 | 92.6% [89.4, 95.8] | 92.6% | 89.4% | -3.2 [-6.5, -0.5] | +0.0 [-1.9, +1.9] | 5.1% | 1.4% | 0.0% |
| jpeg | jpeg30 | 93.1% [89.4, 96.8] | 94.0% | 89.4% | -4.6 [-8.3, -1.4] | +0.9 [+0.0, +2.3] | 4.6% | 0.9% | 0.0% |
| jpeg | jpeg10 | 86.6% [81.5, 91.7] | 87.5% | 89.4% | +1.9 [-2.3, +6.5] | +0.9 [-2.3, +3.7] | 4.2% | 5.6% | 0.0% |
| smallscale | scale0.5 | 88.0% [84.3, 91.7] | 89.8% | 89.4% | -0.5 [-2.3, +1.4] | +1.9 [+0.0, +3.7] | 8.8% | 1.4% | 0.0% |
| smallscale | scale0.35 | 86.1% [82.9, 89.8] | 88.9% | 89.4% | +0.5 [-2.3, +2.8] | +2.8 [+0.5, +5.6] | 8.3% | 2.8% | 0.0% |
| smallscale | scale0.25 | 71.8% [67.1, 75.9] | 71.3% | 89.4% | +18.1 [+13.9, +22.2] | -0.5 [-5.1, +3.7] | 5.1% | 6.0% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 1848 | 96.1% | 99.1% |
| full pipeline | name | 1584 | 81.6% | 96.4% |
| full pipeline | rank | 1320 | 75.8% | 77.9% |
| camera, true geometry | amount | 1848 | 94.9% | 98.7% |
| camera, true geometry | name | 1584 | 81.3% | 96.2% |
| camera, true geometry | rank | 1320 | 78.5% | 80.3% |
| digital reference | amount | 1848 | 100.0% | 100.0% |
| digital reference | name | 1584 | 91.7% | 99.0% |
| digital reference | rank | 1320 | 71.7% | 74.2% |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.555; ECE: 0.212; mean confidence correct 0.708 vs wrong 0.718
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 91.8% ; t=0.5: coverage 79.8%, accuracy 90.4% ; t=0.7: coverage 72.8%, accuracy 92.6% ; t=0.8: coverage 37.7%, accuracy 93.9% ; t=0.9: coverage 0.4%, accuracy 93.8% ; t=0.95: coverage 0.0%, accuracy n/a

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 11 / 12 / 15; per frame: 191 / 226 / 232
- Peak RSS (process tree, sampled): 364 MB; largest child: nan MB; CPU 1.13 core-equivalents; wall 102s; GPU not used
- rapidocr-rec load 0.07s +47 MB

> SIMULATED camera degradations. Not physical-camera accuracy and not GGPoker accuracy. Latency and memory are for the machine in env, not the target M3.
