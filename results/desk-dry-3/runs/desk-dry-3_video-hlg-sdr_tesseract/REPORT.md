# desk-dry-3_video-hlg-sdr_tesseract

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `tesseract` 5.3.4; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 4 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1362-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `38549452f08db9c5cea8f07ce50307315887a219` dirty=False

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 20 | 370 | 84.3% [62.6, 98.3] | 91.1% | 35.0% [0.0, 70.0] | 1.9% | 86.8% | 95.0% | 1.08% |
| digital reference | 20 | 370 | 98.6% [95.8, 100.0] | 99.8% | 75.0% [25.0, 100.0] | 0.0% | 100.0% | 98.6% | 1.35% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +14.3 [+1.4, +37.4] | +40.0 [+10.0, +80.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 84.3% [62.6, 98.3] | n/a | 98.6% | n/a | n/a | 1.9% | 1.1% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 155 | 89.0% | 93.2% |
| full pipeline | name | 140 | 73.6% | 88.7% |
| full pipeline | rank | 75 | 94.7% | 95.6% |
| digital reference | amount | 155 | 100.0% | 100.0% |
| digital reference | name | 140 | 96.4% | 99.6% |
| digital reference | rank | 75 | 100.0% | 100.0% |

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

- AUROC (confidence ranks correct above wrong): 0.956; ECE: 0.054; mean confidence correct 0.905 vs wrong 0.362
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 86.0% ; t=0.5: coverage 88.4%, accuracy 95.0% ; t=0.7: coverage 81.8%, accuracy 98.0% ; t=0.8: coverage 78.0%, accuracy 98.6% ; t=0.9: coverage 69.7%, accuracy 98.8% ; t=0.95: coverage 51.5%, accuracy 98.4%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 81 / 103 / 123; per frame: 1639 / 1914 / 1918
- Peak RSS (process tree, sampled): 587 MB; largest child: 1279 MB; CPU 1.41 core-equivalents; wall 43s; GPU not used
- tesseract load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
