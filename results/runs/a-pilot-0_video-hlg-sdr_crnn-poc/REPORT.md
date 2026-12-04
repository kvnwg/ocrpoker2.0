# a-pilot-0_video-hlg-sdr_crnn-poc

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `crnn-poc` crnn-poc 2026-12-04 14:51; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `9c69112ca3e1fc8b9e9ced419acfaee3ab87580b` dirty=False

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 45 | 840 | 40.5% [36.5, 44.3] | 60.1% | 0.0% [0.0, 0.0] | 5.0% | 61.8% | 63.8% | 4.05% |
| digital reference | 45 | 840 | 85.1% [74.7, 94.5] | 95.8% | 22.2% [0.0, 55.6] | 0.0% | 93.5% | 88.5% | 2.38% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +44.6 [+37.1, +52.1] | +22.2 [+0.0, +55.6] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 40.5% [36.5, 44.3] | n/a | 85.1% | n/a | n/a | 5.0% | 4.0% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 360 | 47.8% | 68.5% |
| full pipeline | name | 330 | 11.2% | 49.6% |
| full pipeline | rank | 150 | 87.3% | 89.4% |
| digital reference | amount | 360 | 93.1% | 98.5% |
| digital reference | name | 330 | 69.7% | 92.6% |
| digital reference | rank | 150 | 100.0% | 100.0% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 0.708

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 4.1 | 30 | 0.0% | 20.0% | 16.7% |
| 10 | 5.2 | 30 | 0.0% | 50.0% | 0.0% |
| 12 | 6.2 | 30 | 0.0% | 10.0% | 50.0% |
| 14 | 7.2 | 30 | 0.0% | 0.0% | 50.0% |
| 17 | 8.8 | 30 | 16.7% | 0.0% | 83.3% |
| 20 | 10.3 | 30 | 30.0% | 0.0% | 83.3% |
| 24 | 12.4 | 30 | 43.3% | 0.0% | 83.3% |
| 29 | 15.0 | 30 | 80.0% | 0.0% | 100.0% |
| 35 | 18.1 | 30 | 100.0% | 0.0% | 83.3% |
| 42 | 21.7 | 30 | 76.7% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 0.708 | none | none | n/a | 0/30 | 0/30 | 0/30 | 0/30 | 5/30 | 9/30 | 13/30 | 24/30 | 30/30 | 23/30 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.941; ECE: 0.239; mean confidence correct 0.893 vs wrong 0.495
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 42.6% ; t=0.5: coverage 65.0%, accuracy 63.8% ; t=0.7: coverage 44.1%, accuracy 82.1% ; t=0.8: coverage 37.8%, accuracy 88.7% ; t=0.9: coverage 30.3%, accuracy 94.6% ; t=0.95: coverage 26.6%, accuracy 97.2%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 6 / 9 / 17; per frame: 160 / 193 / 234
- Peak RSS (process tree, sampled): 479 MB; largest child: 422 MB; CPU 2.74 core-equivalents; wall 11s; GPU not used
- crnn-poc load 0.03s +5 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
