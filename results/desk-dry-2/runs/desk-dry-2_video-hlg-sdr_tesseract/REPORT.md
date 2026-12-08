# desk-dry-2_video-hlg-sdr_tesseract

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `tesseract` 5.3.4; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 4 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1362-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `00185c1107a2f0ca57f2ecd021fa0d3c20d86525` dirty=False

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 20 | 370 | 82.2% [57.7, 97.2] | 90.4% | 30.0% [10.0, 50.0] | 3.0% | 85.7% | 94.3% | 1.08% |
| digital reference | 20 | 370 | 98.6% [95.8, 100.0] | 99.8% | 75.0% [25.0, 100.0] | 0.0% | 100.0% | 98.6% | 1.35% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +16.5 [+2.2, +42.1] | +45.0 [+0.0, +85.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 82.2% [57.7, 97.2] | n/a | 98.6% | n/a | n/a | 3.0% | 1.1% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 155 | 89.0% | 93.0% |
| full pipeline | name | 140 | 70.0% | 87.7% |
| full pipeline | rank | 75 | 90.7% | 92.2% |
| digital reference | amount | 155 | 100.0% | 100.0% |
| digital reference | name | 140 | 96.4% | 99.6% |
| digital reference | rank | 75 | 100.0% | 100.0% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 2.121

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 12.4 | 10 | 0.0% | 40.0% | 100.0% |
| 10 | 15.5 | 10 | 0.0% | 20.0% | 100.0% |
| 12 | 18.6 | 10 | 10.0% | 0.0% | 100.0% |
| 14 | 21.6 | 10 | 20.0% | 0.0% | 100.0% |
| 17 | 26.3 | 10 | 50.0% | 0.0% | 100.0% |
| 20 | 30.9 | 10 | 50.0% | 0.0% | 100.0% |
| 24 | 37.1 | 10 | 50.0% | 0.0% | 100.0% |
| 29 | 44.8 | 10 | 90.0% | 0.0% | 100.0% |
| 35 | 54.1 | 10 | 100.0% | 0.0% | 100.0% |
| 42 | 64.9 | 10 | 90.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 2.121 | none | 29 | 44.8 | 0/10 | 0/10 | 1/10 | 2/10 | 5/10 | 5/10 | 5/10 | 9/10 | 10/10 | 9/10 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.973; ECE: 0.060; mean confidence correct 0.912 vs wrong 0.345
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 84.7% ; t=0.5: coverage 88.3%, accuracy 94.3% ; t=0.7: coverage 81.6%, accuracy 98.3% ; t=0.8: coverage 79.4%, accuracy 98.6% ; t=0.9: coverage 70.2%, accuracy 99.2% ; t=0.95: coverage 52.1%, accuracy 99.5%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 80 / 102 / 132; per frame: 1656 / 2005 / 2212
- Peak RSS (process tree, sampled): 614 MB; largest child: 1233 MB; CPU 1.38 core-equivalents; wall 43s; GPU not used
- tesseract load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
