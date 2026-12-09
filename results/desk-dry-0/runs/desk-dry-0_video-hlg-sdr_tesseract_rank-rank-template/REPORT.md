# desk-dry-0_video-hlg-sdr_tesseract_rank-rank-template

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `rank-template` rank-template fixtures (26 templates), `tesseract` 5.3.4; route `{'rank': 'rank-template'}`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 4 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1422-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `4bd82057c29a6a90a0ee8db5550be89aab653788` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 20 | 370 | 80.5% [56.9, 96.7] | 87.8% | 30.0% [0.0, 60.0] | 4.1% | 84.3% | 92.0% | 2.43% |
| digital reference | 20 | 370 | 97.3% [91.7, 100.0] | 99.6% | 75.0% [25.0, 100.0] | 1.4% | 98.6% | 98.6% | 1.35% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +16.8 [-2.8, +43.1] | +45.0 [-20.0, +100.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 80.5% [56.9, 96.7] | n/a | 97.3% | n/a | n/a | 4.1% | 2.4% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 155 | 77.4% | 85.8% |
| full pipeline | name | 140 | 73.6% | 88.9% |
| full pipeline | rank | 75 | 100.0% | 100.0% |
| digital reference | amount | 155 | 100.0% | 100.0% |
| digital reference | name | 140 | 96.4% | 99.6% |
| digital reference | rank | 75 | 93.3% | 94.4% |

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

- AUROC (confidence ranks correct above wrong): 0.918; ECE: 0.059; mean confidence correct 0.869 vs wrong 0.464
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 83.9% ; t=0.5: coverage 87.9%, accuracy 92.0% ; t=0.7: coverage 78.0%, accuracy 95.3% ; t=0.8: coverage 70.7%, accuracy 96.4% ; t=0.9: coverage 55.8%, accuracy 98.5% ; t=0.95: coverage 32.4%, accuracy 100.0%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 78 / 200 / 371; per frame: 1217 / 3132 / 3273
- Peak RSS (process tree, sampled): 566 MB; largest child: 518 MB; CPU 1.44 core-equivalents; wall 38s; GPU not used
- rank-template load 0.59s +263 MB; tesseract load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
