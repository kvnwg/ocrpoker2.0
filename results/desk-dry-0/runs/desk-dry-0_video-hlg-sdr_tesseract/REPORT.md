# desk-dry-0_video-hlg-sdr_tesseract

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `tesseract` 5.3.4; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 4 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1300-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `64f6968c358f36055f920a60985c520d43d69b2e` dirty=False

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 20 | 370 | 80.5% [56.9, 96.7] | 87.8% | 30.0% [0.0, 60.0] | 4.1% | 85.4% | 92.1% | 2.43% |
| digital reference | 20 | 370 | 98.6% [95.8, 100.0] | 99.8% | 75.0% [25.0, 100.0] | 0.0% | 100.0% | 98.6% | 1.35% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +18.1 [+0.6, +43.1] | +45.0 [-20.0, +100.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 80.5% [56.9, 96.7] | n/a | 98.6% | n/a | n/a | 4.1% | 2.4% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 155 | 77.4% | 85.8% |
| full pipeline | name | 140 | 73.6% | 88.9% |
| full pipeline | rank | 75 | 100.0% | 100.0% |
| digital reference | amount | 155 | 100.0% | 100.0% |
| digital reference | name | 140 | 96.4% | 99.6% |
| digital reference | rank | 75 | 100.0% | 100.0% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 1.204

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 7.0 | 10 | 0.0% | 40.0% | 100.0% |
| 10 | 8.8 | 10 | 0.0% | 50.0% | 100.0% |
| 12 | 10.5 | 10 | 0.0% | 0.0% | 100.0% |
| 14 | 12.3 | 10 | 10.0% | 0.0% | 100.0% |
| 17 | 14.9 | 10 | 90.0% | 0.0% | 100.0% |
| 20 | 17.6 | 10 | 50.0% | 0.0% | 100.0% |
| 24 | 21.1 | 10 | 50.0% | 0.0% | 100.0% |
| 29 | 25.5 | 10 | 50.0% | 0.0% | 100.0% |
| 35 | 30.7 | 10 | 100.0% | 0.0% | 100.0% |
| 42 | 36.9 | 10 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 1.204 | 35 | 35 | 30.7 | 0/10 | 0/10 | 0/10 | 1/10 | 9/10 | 5/10 | 5/10 | 5/10 | 10/10 | 10/10 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.959; ECE: 0.081; mean confidence correct 0.912 vs wrong 0.464
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 83.9% ; t=0.5: coverage 89.0%, accuracy 92.1% ; t=0.7: coverage 84.5%, accuracy 95.7% ; t=0.8: coverage 81.7%, accuracy 96.9% ; t=0.9: coverage 71.3%, accuracy 98.8% ; t=0.95: coverage 46.8%, accuracy 100.0%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 74 / 94 / 106; per frame: 1460 / 1568 / 1588
- Peak RSS (process tree, sampled): 328 MB; largest child: 424 MB; CPU 1.31 core-equivalents; wall 35s; GPU not used
- tesseract load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
