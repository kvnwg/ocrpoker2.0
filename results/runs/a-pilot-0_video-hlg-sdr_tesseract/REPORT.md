# a-pilot-0_video-hlg-sdr_tesseract

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `tesseract` 5.3.4; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `c4c6f02cff227d577784a7b9fd0967d498eef63b` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 45 | 840 | 86.4% [75.2, 95.9] | 88.7% | 51.1% [24.4, 77.8] | 7.3% | 88.9% | 96.1% | 0.83% |
| digital reference | 45 | 840 | 98.8% [97.0, 100.0] | 99.8% | 77.8% [44.4, 100.0] | 0.0% | 100.0% | 98.8% | 1.19% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +12.4 [+1.6, +24.3] | +26.7 [-20.0, +68.9] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 86.4% [75.2, 95.9] | n/a | 98.8% | n/a | n/a | 7.3% | 0.8% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 360 | 87.2% | 88.7% |
| full pipeline | name | 330 | 79.7% | 87.9% |
| full pipeline | rank | 150 | 99.3% | 99.4% |
| digital reference | amount | 360 | 100.0% | 100.0% |
| digital reference | name | 330 | 97.0% | 99.6% |
| digital reference | rank | 150 | 100.0% | 100.0% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 0.708

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 4.1 | 30 | 0.0% | 83.3% | 100.0% |
| 10 | 5.2 | 30 | 3.3% | 53.3% | 100.0% |
| 12 | 6.2 | 30 | 40.0% | 43.3% | 100.0% |
| 14 | 7.2 | 30 | 73.3% | 10.0% | 100.0% |
| 17 | 8.8 | 30 | 83.3% | 10.0% | 100.0% |
| 20 | 10.3 | 30 | 66.7% | 0.0% | 100.0% |
| 24 | 12.4 | 30 | 76.7% | 0.0% | 100.0% |
| 29 | 15.0 | 30 | 100.0% | 0.0% | 100.0% |
| 35 | 18.1 | 30 | 100.0% | 0.0% | 100.0% |
| 42 | 21.7 | 30 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 0.708 | 29 | 29 | 15.0 | 0/30 | 1/30 | 12/30 | 22/30 | 25/30 | 20/30 | 23/30 | 30/30 | 30/30 | 30/30 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.970; ECE: 0.059; mean confidence correct 0.915 vs wrong 0.487
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 93.2% ; t=0.5: coverage 95.9%, accuracy 96.1% ; t=0.7: coverage 90.4%, accuracy 98.4% ; t=0.8: coverage 87.7%, accuracy 99.0% ; t=0.9: coverage 77.5%, accuracy 99.8% ; t=0.95: coverage 55.7%, accuracy 100.0%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 97 / 125 / 142; per frame: 1848 / 2120 / 2169
- Peak RSS (process tree, sampled): 329 MB; largest child: 422 MB; CPU 1.30 core-equivalents; wall 103s; GPU not used
- tesseract load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
