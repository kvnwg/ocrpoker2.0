# a-pilot-0_video-hlg-sdr_crnn-poc

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `crnn-poc` crnn-poc 2026-12-04 15:15; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `0bfe8430339be7411b5f859f2370bd3fd9c4601d` dirty=False

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 45 | 840 | 44.8% [40.3, 49.0] | 65.6% | 0.0% [0.0, 0.0] | 3.6% | 73.3% | 60.7% | 5.12% |
| digital reference | 45 | 840 | 90.5% [81.2, 98.2] | 97.0% | 55.6% [22.2, 88.9] | 0.0% | 96.4% | 93.2% | 1.79% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +45.7 [+38.1, +52.2] | +55.6 [+22.2, +88.9] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 44.8% [40.3, 49.0] | n/a | 90.5% | n/a | n/a | 3.6% | 5.1% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 360 | 54.4% | 75.6% |
| full pipeline | name | 330 | 12.7% | 53.7% |
| full pipeline | rank | 150 | 92.0% | 93.3% |
| digital reference | amount | 360 | 97.2% | 99.6% |
| digital reference | name | 330 | 78.8% | 94.1% |
| digital reference | rank | 150 | 100.0% | 100.0% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 0.708

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 4.1 | 30 | 0.0% | 16.7% | 33.3% |
| 10 | 5.2 | 30 | 0.0% | 50.0% | 50.0% |
| 12 | 6.2 | 30 | 0.0% | 6.7% | 33.3% |
| 14 | 7.2 | 30 | 0.0% | 0.0% | 83.3% |
| 17 | 8.8 | 30 | 40.0% | 0.0% | 83.3% |
| 20 | 10.3 | 30 | 50.0% | 0.0% | 83.3% |
| 24 | 12.4 | 30 | 43.3% | 0.0% | 83.3% |
| 29 | 15.0 | 30 | 86.7% | 0.0% | 100.0% |
| 35 | 18.1 | 30 | 86.7% | 0.0% | 100.0% |
| 42 | 21.7 | 30 | 66.7% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 0.708 | none | none | n/a | 0/30 | 0/30 | 0/30 | 0/30 | 12/30 | 15/30 | 13/30 | 26/30 | 26/30 | 20/30 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.950; ECE: 0.252; mean confidence correct 0.922 vs wrong 0.538
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 46.4% ; t=0.5: coverage 76.0%, accuracy 60.7% ; t=0.7: coverage 52.2%, accuracy 80.9% ; t=0.8: coverage 44.1%, accuracy 88.0% ; t=0.9: coverage 36.8%, accuracy 93.3% ; t=0.95: coverage 32.8%, accuracy 96.6%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 102 / 1864 / 1940; per frame: 12148 / 28094 / 30305
- Peak RSS (process tree, sampled): 476 MB; largest child: 423 MB; CPU 1.97 core-equivalents; wall 666s; GPU not used
- crnn-poc load 0.24s +5 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
