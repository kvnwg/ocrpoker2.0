# desk-dry-3_video-hlg-sdr_tesseract_rank-rank-template

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `rank-template` rank-template fixtures (26 templates), `tesseract` 5.3.4; route `{'rank': 'rank-template'}`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 4 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1422-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `5f1e90eaf1cf034cb5bc6f73ffef44cff0bcea04` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 20 | 370 | 85.1% [62.8, 99.4] | 91.2% | 45.0% [0.0, 90.0] | 1.9% | 87.3% | 95.4% | 1.08% |
| digital reference | 20 | 370 | 97.3% [91.7, 100.0] | 99.6% | 75.0% [25.0, 100.0] | 1.4% | 98.6% | 98.6% | 1.35% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +12.2 [-3.1, +36.9] | +30.0 [+0.0, +75.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 85.1% [62.8, 99.4] | n/a | 97.3% | n/a | n/a | 1.9% | 1.1% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 155 | 89.0% | 93.2% |
| full pipeline | name | 140 | 73.6% | 88.7% |
| full pipeline | rank | 75 | 98.7% | 98.9% |
| digital reference | amount | 155 | 100.0% | 100.0% |
| digital reference | name | 140 | 96.4% | 99.6% |
| digital reference | rank | 75 | 93.3% | 94.4% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 2.158

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 12.6 | 10 | 0.0% | 50.0% | 100.0% |
| 10 | 15.7 | 10 | 0.0% | 10.0% | 100.0% |
| 12 | 18.9 | 10 | 0.0% | 0.0% | 100.0% |
| 14 | 22.0 | 10 | 30.0% | 0.0% | 100.0% |
| 17 | 26.7 | 10 | 60.0% | 0.0% | 100.0% |
| 20 | 31.5 | 10 | 50.0% | 0.0% | 100.0% |
| 24 | 37.8 | 10 | 80.0% | 0.0% | 100.0% |
| 29 | 45.6 | 10 | 100.0% | 0.0% | 100.0% |
| 35 | 55.1 | 10 | 100.0% | 0.0% | 100.0% |
| 42 | 66.1 | 10 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 2.158 | 29 | 29 | 45.6 | 0/10 | 0/10 | 0/10 | 3/10 | 6/10 | 5/10 | 8/10 | 10/10 | 10/10 | 10/10 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.942; ECE: 0.076; mean confidence correct 0.875 vs wrong 0.352
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 86.8% ; t=0.5: coverage 89.0%, accuracy 95.4% ; t=0.7: coverage 79.6%, accuracy 97.9% ; t=0.8: coverage 71.1%, accuracy 98.4% ; t=0.9: coverage 59.5%, accuracy 98.6% ; t=0.95: coverage 40.5%, accuracy 98.0%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 79 / 95 / 120; per frame: 1243 / 1849 / 1876
- Peak RSS (process tree, sampled): 847 MB; largest child: 1278 MB; CPU 1.46 core-equivalents; wall 36s; GPU not used
- rank-template load 0.66s +262 MB; tesseract load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
