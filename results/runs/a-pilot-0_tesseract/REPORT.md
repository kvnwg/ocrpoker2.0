# a-pilot-0_tesseract

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `tesseract` 5.5.5; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: macOS-27.0.1-arm64-arm-64bit-Mach-O (arm64), 8 CPUs, 8.6 GB. Commit `64b165546af278db38330af38e3813a2ea658c29` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 25 | 464 | 91.2% [83.0, 97.1] | 95.3% | 52.0% [21.7, 76.9] | 1.7% | 93.3% | 96.3% | 0.86% |
| digital reference | 25 | 464 | 99.4% [97.9, 100.0] | 99.7% | 88.0% [60.0, 100.0] | 0.0% | 99.4% | 100.0% | 0.00% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +8.2 [+2.9, +15.1] | +36.0 [+12.0, +63.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | dist-110_yaw-0_light-room_lock-on_mount-tripod | 90.5% [76.9, 100.0] | n/a | 100.0% | n/a | n/a | 0.0% | 0.0% | 0.0% |
| physical | dist-40_yaw-0_light-room_lock-on_mount-tripod | 94.0% [90.2, 97.6] | n/a | 99.4% | n/a | n/a | 0.6% | 0.6% | 0.0% |
| physical | dist-40_yaw-30_light-room_lock-on_mount-tripod | 82.4% [53.8, 100.0] | n/a | 98.6% | n/a | n/a | 6.8% | 2.7% | 0.0% |
| physical | dist-40_yaw-45_light-room_lock-on_mount-tripod | 89.2% [78.9, 100.0] | n/a | 98.6% | n/a | n/a | 2.7% | 1.4% | 0.0% |
| physical | dist-70_yaw-0_light-room_lock-on_mount-tripod | 95.9% [88.5, 100.0] | n/a | 100.0% | n/a | n/a | 0.0% | 0.0% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 196 | 91.8% | 95.7% |
| full pipeline | name | 178 | 86.0% | 94.5% |
| full pipeline | rank | 90 | 100.0% | 100.0% |
| digital reference | amount | 196 | 98.5% | 99.4% |
| digital reference | name | 178 | 100.0% | 100.0% |
| digital reference | rank | 90 | 100.0% | 100.0% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 2.156

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 12.6 | 14 | 21.4% | 21.4% | 100.0% |
| 10 | 15.7 | 14 | 42.9% | 7.1% | 100.0% |
| 12 | 18.9 | 14 | 78.6% | 7.1% | 78.6% |
| 14 | 22.0 | 14 | 78.6% | 14.3% | 100.0% |
| 17 | 26.7 | 14 | 78.6% | 7.1% | 100.0% |
| 20 | 31.4 | 14 | 85.7% | 0.0% | 100.0% |
| 24 | 37.7 | 14 | 92.9% | 0.0% | 100.0% |
| 29 | 45.6 | 14 | 100.0% | 0.0% | 100.0% |
| 35 | 55.0 | 14 | 100.0% | 0.0% | 100.0% |
| 42 | 66.0 | 14 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dist-110_yaw-0_light-room_lock-on_mount-tripod | 0.996 | 24 | 24 | 17.4 | 0/2 | 0/2 | 1/2 | 2/2 | 2/2 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| dist-40_yaw-0_light-room_lock-on_mount-tripod | 2.905 | 17 | 17 | 36.0 | 3/6 | 4/6 | 6/6 | 5/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| dist-40_yaw-30_light-room_lock-on_mount-tripod | 2.344 | 29 | 29 | 49.5 | 0/2 | 0/2 | 0/2 | 0/2 | 0/2 | 1/2 | 1/2 | 2/2 | 2/2 | 2/2 |
| dist-40_yaw-45_light-room_lock-on_mount-tripod | 1.769 | 20 | 20 | 25.8 | 0/2 | 1/2 | 2/2 | 2/2 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| dist-70_yaw-0_light-room_lock-on_mount-tripod | 1.833 | 12 | 12 | 16.0 | 0/2 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.974; ECE: 0.063; mean confidence correct 0.914 vs wrong 0.439
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 92.8% ; t=0.5: coverage 95.0%, accuracy 96.3% ; t=0.7: coverage 91.2%, accuracy 97.8% ; t=0.8: coverage 87.1%, accuracy 99.0% ; t=0.9: coverage 78.5%, accuracy 100.0% ; t=0.95: coverage 55.0%, accuracy 100.0%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 60 / 66 / 70; per frame: 1236 / 1451 / 1597
- Peak RSS (process tree, sampled): 1102 MB; largest child: 37 MB; CPU 0.96 core-equivalents; wall 48s; GPU not used
- tesseract load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
