# a-pilot-0_video_rapidocr-rec

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `rapidocr-rec` 1.2.3; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `c4c6f02cff227d577784a7b9fd0967d498eef63b` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 45 | 840 | 62.1% [47.7, 76.4] | 80.6% | 0.0% [0.0, 0.0] | 11.8% | 73.7% | 71.6% | 3.45% |
| digital reference | 45 | 840 | 91.1% [86.5, 95.2] | 98.6% | 22.2% [0.0, 55.6] | 4.2% | 85.7% | 94.4% | 2.38% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +28.9 [+15.7, +42.8] | +22.2 [+0.0, +55.6] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 62.1% [47.7, 76.4] | n/a | 91.1% | n/a | n/a | 11.8% | 3.5% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 360 | 77.5% | 85.6% |
| full pipeline | name | 330 | 40.6% | 75.8% |
| full pipeline | rank | 150 | 72.7% | 77.2% |
| digital reference | amount | 360 | 97.2% | 99.6% |
| digital reference | name | 330 | 90.9% | 98.7% |
| digital reference | rank | 150 | 76.7% | 80.6% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 0.708

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 4.1 | 30 | 0.0% | 96.7% | 50.0% |
| 10 | 5.2 | 30 | 0.0% | 90.0% | 83.3% |
| 12 | 6.2 | 30 | 0.0% | 13.3% | 83.3% |
| 14 | 7.2 | 30 | 3.3% | 0.0% | 83.3% |
| 17 | 8.8 | 30 | 16.7% | 0.0% | 100.0% |
| 20 | 10.3 | 30 | 33.3% | 0.0% | 100.0% |
| 24 | 12.4 | 30 | 50.0% | 0.0% | 100.0% |
| 29 | 15.0 | 30 | 73.3% | 0.0% | 100.0% |
| 35 | 18.1 | 30 | 76.7% | 0.0% | 100.0% |
| 42 | 21.7 | 30 | 83.3% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 0.708 | none | none | n/a | 0/30 | 0/30 | 0/30 | 1/30 | 5/30 | 10/30 | 15/30 | 22/30 | 23/30 | 25/30 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.675; ECE: 0.090; mean confidence correct 0.719 vs wrong 0.639
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 70.4% ; t=0.5: coverage 83.5%, accuracy 71.6% ; t=0.7: coverage 67.6%, accuracy 77.8% ; t=0.8: coverage 24.8%, accuracy 84.2% ; t=0.9: coverage 0.1%, accuracy 0.0% ; t=0.95: coverage 0.0%, accuracy n/a

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 9 / 11 / 15; per frame: 180 / 213 / 226
- Peak RSS (process tree, sampled): 361 MB; largest child: 328 MB; CPU 3.59 core-equivalents; wall 12s; GPU not used
- rapidocr-rec load 0.08s +8 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
