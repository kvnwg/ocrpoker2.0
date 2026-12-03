# v1_sim_dev_tesseract

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

- Engines: `tesseract` 5.3.4; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 12 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 2 CPUs, 8.4 GB. Commit `d8cd0f9a705ae12b3b6573a4e5dd499a06afc679` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 264 | 4752 | 85.4% [83.6, 86.8] | 91.4% | 36.0% [24.6, 46.6] | 5.5% | 89.8% | 93.6% | 2.86% |
| camera, true geometry | 264 | 4752 | 84.7% [83.2, 85.9] | 91.0% | 35.2% [22.7, 47.3] | 6.1% | 89.4% | 93.3% | 2.57% |
| digital reference | 264 | 4752 | 98.1% [96.3, 99.5] | 99.7% | 66.7% [33.3, 91.7] | 0.0% | 99.5% | 98.1% | 1.85% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera (reference to true-geometry camera frame) | +13.5 [+12.5, +14.3] | +31.4 [+12.1, +49.6] |
| localization and identification (true to estimated geometry) | -0.8 [-1.3, -0.2] | -0.8 [-6.1, +4.5] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| clean | clean | 97.7% [95.4, 99.5] | 98.1% | 98.1% | +0.0 [-1.4, +1.4] | +0.5 [-0.9, +1.9] | 0.0% | 1.4% | 0.0% |
| tilt | tilt15 | 96.3% [92.1, 99.1] | 98.1% | 98.1% | +0.0 [-1.4, +1.4] | +1.9 [-0.5, +5.1] | 0.0% | 1.9% | 0.0% |
| tilt | tilt30 | 95.8% [92.6, 98.6] | 96.3% | 98.1% | +1.9 [+0.5, +3.2] | +0.5 [-2.3, +3.2] | 0.0% | 1.4% | 0.0% |
| tilt | tilt45 | 96.8% [94.0, 99.1] | 96.3% | 98.1% | +1.9 [+0.0, +4.2] | -0.5 [-3.7, +2.8] | 0.5% | 0.0% | 0.0% |
| glare | glare0.3 | 96.3% [91.7, 99.5] | 98.1% | 98.1% | +0.0 [+0.0, +0.0] | +1.9 [+0.0, +5.1] | 0.0% | 1.9% | 0.0% |
| glare | glare0.6 | 89.8% [86.1, 93.5] | 90.3% | 98.1% | +7.9 [+4.6, +11.6] | +0.5 [-0.9, +1.9] | 2.8% | 2.8% | 0.0% |
| glare | glare1.0 | 78.7% [73.1, 84.3] | 78.2% | 98.1% | +19.9 [+14.4, +25.5] | -0.5 [-2.3, +0.9] | 9.3% | 2.8% | 0.0% |
| moire | moire0.3 | 89.8% [86.6, 92.6] | 91.2% | 98.1% | +6.9 [+3.2, +10.2] | +1.4 [-2.3, +5.6] | 0.5% | 2.8% | 0.0% |
| moire | moire0.6 | 84.7% [81.5, 87.5] | 79.2% | 98.1% | +19.0 [+13.0, +26.4] | -5.6 [-13.9, +1.9] | 1.4% | 4.6% | 0.0% |
| moire | moire1.0 | 42.6% [34.2, 50.9] | 33.8% | 98.1% | +64.4 [+53.7, +75.9] | -8.8 [-13.9, -2.3] | 27.8% | 6.5% | 0.0% |
| blur | blur1.0 | 99.1% [97.7, 100.0] | 97.2% | 98.1% | +0.9 [-0.9, +2.8] | -1.9 [-3.2, -0.5] | 0.0% | 0.5% | 0.0% |
| blur | blur2.0 | 79.2% [72.7, 85.2] | 78.2% | 98.1% | +19.9 [+14.8, +25.5] | -0.9 [-3.2, +0.9] | 6.9% | 7.4% | 0.0% |
| blur | blur3.5 | 11.6% [7.9, 14.8] | 11.1% | 98.1% | +87.0 [+82.9, +90.7] | -0.5 [-2.3, +1.4] | 69.0% | 2.3% | 0.0% |
| exposure | ev-2.0 | 96.3% [94.0, 98.6] | 97.2% | 98.1% | +0.9 [-0.9, +2.8] | +0.9 [+0.0, +2.3] | 0.0% | 1.9% | 0.0% |
| exposure | ev-1.0 | 96.8% [93.5, 99.1] | 97.2% | 98.1% | +0.9 [+0.0, +2.3] | +0.5 [+0.0, +1.4] | 0.0% | 2.3% | 0.0% |
| exposure | ev+1.0 | 98.1% [95.8, 100.0] | 97.7% | 98.1% | +0.5 [-0.9, +2.3] | -0.5 [-2.3, +1.4] | 0.0% | 0.9% | 0.0% |
| jpeg | jpeg60 | 94.9% [91.7, 97.7] | 95.4% | 98.1% | +2.8 [+0.5, +5.1] | +0.5 [-1.9, +2.8] | 0.5% | 2.3% | 0.0% |
| jpeg | jpeg30 | 94.4% [91.2, 97.7] | 95.8% | 98.1% | +2.3 [+0.9, +3.7] | +1.4 [-0.5, +3.7] | 0.5% | 2.3% | 0.0% |
| jpeg | jpeg10 | 96.3% [93.1, 99.1] | 94.4% | 98.1% | +3.7 [+0.9, +6.9] | -1.9 [-4.2, +0.0] | 0.0% | 3.2% | 0.0% |
| smallscale | scale0.5 | 95.8% [93.1, 98.1] | 96.3% | 98.1% | +1.9 [-0.5, +4.2] | +0.5 [-0.9, +2.3] | 0.9% | 1.4% | 0.0% |
| smallscale | scale0.35 | 91.7% [88.4, 94.4] | 90.3% | 98.1% | +7.9 [+5.1, +10.6] | -1.4 [-3.2, +0.5] | 0.0% | 3.2% | 0.0% |
| smallscale | scale0.25 | 56.9% [52.3, 61.1] | 52.3% | 98.1% | +45.8 [+40.7, +50.5] | -4.6 [-7.4, -1.9] | 0.5% | 9.3% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 1848 | 85.9% | 91.3% |
| full pipeline | name | 1584 | 78.3% | 91.2% |
| full pipeline | rank | 1320 | 93.3% | 93.3% |
| camera, true geometry | amount | 1848 | 85.6% | 90.8% |
| camera, true geometry | name | 1584 | 77.7% | 91.1% |
| camera, true geometry | rank | 1320 | 91.7% | 91.7% |
| digital reference | amount | 1848 | 100.0% | 100.0% |
| digital reference | name | 1584 | 94.4% | 99.3% |
| digital reference | rank | 1320 | 100.0% | 100.0% |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.920; ECE: 0.049; mean confidence correct 0.923 vs wrong 0.579
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 90.4% ; t=0.5: coverage 95.0%, accuracy 93.6% ; t=0.7: coverage 91.9%, accuracy 95.6% ; t=0.8: coverage 89.3%, accuracy 96.6% ; t=0.9: coverage 81.7%, accuracy 97.9% ; t=0.95: coverage 59.9%, accuracy 99.0%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 71 / 89 / 109; per frame: 1352 / 1487 / 1552
- Peak RSS (process tree, sampled): 676 MB; largest child: 348 MB; CPU 1.07 core-equivalents; wall 733s; GPU not used
- tesseract load 0.00s +0 MB

> SIMULATED camera degradations. Not physical-camera accuracy and not GGPoker accuracy. Latency and memory are for the machine in env, not the target M3.
