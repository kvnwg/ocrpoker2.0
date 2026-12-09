# desk-dry-1_video-hlg-sdr_tesseract_rank-rank-template

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `rank-template` rank-template fixtures (26 templates), `tesseract` 5.3.4; route `{'rank': 'rank-template'}`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 4 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1422-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `5f1e90eaf1cf034cb5bc6f73ffef44cff0bcea04` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 20 | 370 | 76.5% [49.5, 92.2] | 84.9% | 0.0% [0.0, 0.0] | 5.1% | 82.2% | 91.4% | 1.62% |
| digital reference | 20 | 370 | 97.3% [91.7, 100.0] | 99.6% | 75.0% [25.0, 100.0] | 1.4% | 98.6% | 98.6% | 1.35% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +20.8 [+1.1, +50.0] | +75.0 [+25.0, +100.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 76.5% [49.5, 92.2] | n/a | 97.3% | n/a | n/a | 5.1% | 1.6% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 155 | 78.7% | 84.2% |
| full pipeline | name | 140 | 65.0% | 85.0% |
| full pipeline | rank | 75 | 93.3% | 94.4% |
| digital reference | amount | 155 | 100.0% | 100.0% |
| digital reference | name | 140 | 96.4% | 99.6% |
| digital reference | rank | 75 | 93.3% | 94.4% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 2.112

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 12.3 | 10 | 0.0% | 50.0% | 100.0% |
| 10 | 15.4 | 10 | 0.0% | 40.0% | 100.0% |
| 12 | 18.5 | 10 | 0.0% | 0.0% | 100.0% |
| 14 | 21.6 | 10 | 0.0% | 20.0% | 100.0% |
| 17 | 26.2 | 10 | 0.0% | 0.0% | 100.0% |
| 20 | 30.8 | 10 | 70.0% | 0.0% | 100.0% |
| 24 | 36.9 | 10 | 50.0% | 0.0% | 100.0% |
| 29 | 44.6 | 10 | 50.0% | 0.0% | 100.0% |
| 35 | 53.9 | 10 | 100.0% | 0.0% | 100.0% |
| 42 | 64.7 | 10 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 2.112 | 35 | 35 | 53.9 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 7/10 | 5/10 | 5/10 | 10/10 | 10/10 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.949; ECE: 0.067; mean confidence correct 0.879 vs wrong 0.386
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 80.6% ; t=0.5: coverage 86.6%, accuracy 91.4% ; t=0.7: coverage 77.8%, accuracy 95.2% ; t=0.8: coverage 69.8%, accuracy 97.6% ; t=0.9: coverage 52.1%, accuracy 98.9% ; t=0.95: coverage 35.6%, accuracy 100.0%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 79 / 87 / 101; per frame: 1231 / 1849 / 1924
- Peak RSS (process tree, sampled): 878 MB; largest child: 1233 MB; CPU 1.24 core-equivalents; wall 43s; GPU not used
- rank-template load 0.66s +240 MB; tesseract load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
