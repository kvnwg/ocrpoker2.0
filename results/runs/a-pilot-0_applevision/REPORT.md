# a-pilot-0_applevision

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `applevision` macOS 27.0.1; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: macOS-27.0.1-arm64-arm-64bit-Mach-O (arm64), 8 CPUs, 8.6 GB. Commit `64b165546af278db38330af38e3813a2ea658c29` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 25 | 464 | 87.1% [82.0, 91.9] | 97.8% | 12.0% [2.3, 29.4] | 7.3% | 92.7% | 94.0% | 5.39% |
| digital reference | 25 | 464 | 87.3% [80.7, 96.0] | 98.1% | 28.0% [2.7, 66.7] | 9.5% | 90.5% | 96.4% | 3.23% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +0.2 [-7.8, +7.2] | +16.0 [+0.0, +40.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | dist-110_yaw-0_light-room_lock-on_mount-tripod | 87.8% [81.1, 93.1] | n/a | 85.1% | n/a | n/a | 5.4% | 6.8% | 0.0% |
| physical | dist-40_yaw-0_light-room_lock-on_mount-tripod | 88.7% [82.3, 94.8] | n/a | 91.1% | n/a | n/a | 7.7% | 3.6% | 0.0% |
| physical | dist-40_yaw-30_light-room_lock-on_mount-tripod | 78.4% [73.6, 85.1] | n/a | 85.1% | n/a | n/a | 9.5% | 10.8% | 0.0% |
| physical | dist-40_yaw-45_light-room_lock-on_mount-tripod | 89.2% [81.9, 94.7] | n/a | 85.1% | n/a | n/a | 6.8% | 4.1% | 0.0% |
| physical | dist-70_yaw-0_light-room_lock-on_mount-tripod | 89.2% [81.9, 94.7] | n/a | 85.1% | n/a | n/a | 6.8% | 4.1% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 196 | 98.0% | 99.3% |
| full pipeline | name | 178 | 87.6% | 98.4% |
| full pipeline | rank | 90 | 62.2% | 68.5% |
| digital reference | amount | 196 | 100.0% | 100.0% |
| digital reference | name | 178 | 91.6% | 99.0% |
| digital reference | rank | 90 | 51.1% | 59.3% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 2.156

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 12.6 | 14 | 64.3% | 0.0% | 100.0% |
| 10 | 15.7 | 14 | 78.6% | 0.0% | 100.0% |
| 12 | 18.9 | 14 | 92.9% | 0.0% | 100.0% |
| 14 | 22.0 | 14 | 100.0% | 0.0% | 100.0% |
| 17 | 26.7 | 14 | 100.0% | 0.0% | 100.0% |
| 20 | 31.4 | 14 | 100.0% | 0.0% | 100.0% |
| 24 | 37.7 | 14 | 100.0% | 0.0% | 100.0% |
| 29 | 45.6 | 14 | 100.0% | 0.0% | 100.0% |
| 35 | 55.0 | 14 | 100.0% | 0.0% | 100.0% |
| 42 | 66.0 | 14 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dist-110_yaw-0_light-room_lock-on_mount-tripod | 0.996 | 12 | 12 | 8.7 | 1/2 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| dist-40_yaw-0_light-room_lock-on_mount-tripod | 2.905 | 8 | 8 | 16.9 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| dist-40_yaw-30_light-room_lock-on_mount-tripod | 2.344 | 14 | 14 | 23.9 | 0/2 | 0/2 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| dist-40_yaw-45_light-room_lock-on_mount-tripod | 1.769 | 10 | 10 | 12.9 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| dist-70_yaw-0_light-room_lock-on_mount-tripod | 1.833 | 10 | 10 | 13.4 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.519; ECE: 0.059; mean confidence correct 1.000 vs wrong 0.981
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 94.0% ; t=0.5: coverage 100.0%, accuracy 94.0% ; t=0.7: coverage 99.8%, accuracy 94.2% ; t=0.8: coverage 99.8%, accuracy 94.2% ; t=0.9: coverage 99.8%, accuracy 94.2% ; t=0.95: coverage 99.8%, accuracy 94.2%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 14 / 18 / 23; per frame: 380 / 445 / 612
- Peak RSS (process tree, sampled): 1080 MB; largest child: 37 MB; CPU 2.17 core-equivalents; wall 17s; GPU not used
- applevision load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
