# a-pilot-0_video-hlg-sdr_tesseract-wl

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `tesseract+wl` 5.3.4; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `c4c6f02cff227d577784a7b9fd0967d498eef63b` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 45 | 840 | 85.6% [74.3, 95.1] | 87.9% | 44.4% [22.2, 68.9] | 8.3% | 85.7% | 97.8% | 0.60% |
| digital reference | 45 | 840 | 99.4% [98.2, 100.0] | 99.9% | 88.9% [66.7, 100.0] | 0.6% | 98.2% | 100.0% | 0.00% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +13.8 [+4.1, +25.5] | +44.4 [+17.8, +71.1] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 85.6% [74.3, 95.1] | n/a | 99.4% | n/a | n/a | 8.3% | 0.6% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 360 | 87.2% | 87.6% |
| full pipeline | name | 330 | 79.4% | 87.6% |
| full pipeline | rank | 150 | 95.3% | 96.1% |
| digital reference | amount | 360 | 100.0% | 100.0% |
| digital reference | name | 330 | 100.0% | 100.0% |
| digital reference | rank | 150 | 96.7% | 97.2% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 0.708

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 4.1 | 30 | 0.0% | 80.0% | 100.0% |
| 10 | 5.2 | 30 | 3.3% | 53.3% | 100.0% |
| 12 | 6.2 | 30 | 36.7% | 43.3% | 100.0% |
| 14 | 7.2 | 30 | 66.7% | 20.0% | 100.0% |
| 17 | 8.8 | 30 | 80.0% | 13.3% | 100.0% |
| 20 | 10.3 | 30 | 66.7% | 0.0% | 100.0% |
| 24 | 12.4 | 30 | 76.7% | 0.0% | 100.0% |
| 29 | 15.0 | 30 | 100.0% | 0.0% | 100.0% |
| 35 | 18.1 | 30 | 100.0% | 0.0% | 100.0% |
| 42 | 21.7 | 30 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 0.708 | 29 | 29 | 15.0 | 0/30 | 1/30 | 11/30 | 20/30 | 24/30 | 20/30 | 23/30 | 30/30 | 30/30 | 30/30 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.976; ECE: 0.066; mean confidence correct 0.908 vs wrong 0.299
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 93.4% ; t=0.5: coverage 93.5%, accuracy 97.8% ; t=0.7: coverage 89.7%, accuracy 99.0% ; t=0.8: coverage 87.3%, accuracy 99.3% ; t=0.9: coverage 77.3%, accuracy 100.0% ; t=0.95: coverage 56.4%, accuracy 100.0%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 98 / 127 / 146; per frame: 1898 / 2113 / 2171
- Peak RSS (process tree, sampled): 338 MB; largest child: 422 MB; CPU 1.31 core-equivalents; wall 105s; GPU not used
- tesseract+wl load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
