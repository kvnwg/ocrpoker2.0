# a-pilot-0_rapidocr-rec

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `rapidocr-rec` 1.2.3; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: macOS-27.0.1-arm64-arm-64bit-Mach-O (arm64), 8 CPUs, 8.6 GB. Commit `64b165546af278db38330af38e3813a2ea658c29` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 25 | 464 | 77.4% [70.1, 84.0] | 93.6% | 0.0% [0.0, 0.0] | 6.0% | 81.7% | 82.6% | 4.31% |
| digital reference | 25 | 464 | 88.6% [83.1, 93.7] | 98.3% | 8.0% [0.0, 26.7] | 5.8% | 84.5% | 93.4% | 2.59% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +11.2 [+5.5, +18.6] | +8.0 [+0.0, +26.7] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | dist-110_yaw-0_light-room_lock-on_mount-tripod | 77.0% [70.8, 83.3] | n/a | 86.5% | n/a | n/a | 6.8% | 6.8% | 0.0% |
| physical | dist-40_yaw-0_light-room_lock-on_mount-tripod | 76.8% [62.8, 88.0] | n/a | 89.9% | n/a | n/a | 4.8% | 3.6% | 0.0% |
| physical | dist-40_yaw-30_light-room_lock-on_mount-tripod | 70.3% [60.3, 77.8] | n/a | 89.2% | n/a | n/a | 8.1% | 5.4% | 0.0% |
| physical | dist-40_yaw-45_light-room_lock-on_mount-tripod | 82.4% [78.9, 86.5] | n/a | 89.2% | n/a | n/a | 5.4% | 2.7% | 0.0% |
| physical | dist-70_yaw-0_light-room_lock-on_mount-tripod | 81.1% [75.0, 86.5] | n/a | 86.5% | n/a | n/a | 6.8% | 4.1% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 196 | 87.8% | 96.1% |
| full pipeline | name | 178 | 69.1% | 92.4% |
| full pipeline | rank | 90 | 71.1% | 75.9% |
| digital reference | amount | 196 | 96.9% | 99.6% |
| digital reference | name | 178 | 88.8% | 98.6% |
| digital reference | rank | 90 | 70.0% | 75.0% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 2.156

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 12.6 | 14 | 14.3% | 0.0% | 71.4% |
| 10 | 15.7 | 14 | 35.7% | 7.1% | 71.4% |
| 12 | 18.9 | 14 | 50.0% | 0.0% | 71.4% |
| 14 | 22.0 | 14 | 71.4% | 0.0% | 92.9% |
| 17 | 26.7 | 14 | 57.1% | 0.0% | 100.0% |
| 20 | 31.4 | 14 | 78.6% | 7.1% | 78.6% |
| 24 | 37.7 | 14 | 64.3% | 7.1% | 100.0% |
| 29 | 45.6 | 14 | 100.0% | 0.0% | 100.0% |
| 35 | 55.0 | 14 | 92.9% | 0.0% | 100.0% |
| 42 | 66.0 | 14 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dist-110_yaw-0_light-room_lock-on_mount-tripod | 0.996 | 29 | 29 | 21.1 | 1/2 | 1/2 | 1/2 | 2/2 | 1/2 | 2/2 | 1/2 | 2/2 | 2/2 | 2/2 |
| dist-40_yaw-0_light-room_lock-on_mount-tripod | 2.905 | 42 | 42 | 88.9 | 0/6 | 2/6 | 3/6 | 3/6 | 3/6 | 3/6 | 4/6 | 6/6 | 5/6 | 6/6 |
| dist-40_yaw-30_light-room_lock-on_mount-tripod | 2.344 | 29 | 29 | 49.5 | 0/2 | 0/2 | 0/2 | 1/2 | 1/2 | 2/2 | 1/2 | 2/2 | 2/2 | 2/2 |
| dist-40_yaw-45_light-room_lock-on_mount-tripod | 1.769 | 14 | 12 | 15.5 | 0/2 | 1/2 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| dist-70_yaw-0_light-room_lock-on_mount-tripod | 1.833 | 29 | 29 | 38.8 | 1/2 | 1/2 | 2/2 | 2/2 | 1/2 | 2/2 | 1/2 | 2/2 | 2/2 | 2/2 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.622; ECE: 0.117; mean confidence correct 0.740 vs wrong 0.691
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 82.3% ; t=0.5: coverage 86.9%, accuracy 82.6% ; t=0.7: coverage 75.7%, accuracy 86.7% ; t=0.8: coverage 39.4%, accuracy 88.4% ; t=0.9: coverage 0.2%, accuracy 0.0% ; t=0.95: coverage 0.0%, accuracy n/a

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 5 / 8 / 11; per frame: 202 / 266 / 276
- Peak RSS (process tree, sampled): 1102 MB; largest child: 37 MB; CPU 4.01 core-equivalents; wall 11s; GPU not used
- rapidocr-rec load 0.10s +18 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
