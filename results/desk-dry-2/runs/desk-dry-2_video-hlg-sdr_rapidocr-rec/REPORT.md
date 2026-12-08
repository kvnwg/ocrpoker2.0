# desk-dry-2_video-hlg-sdr_rapidocr-rec

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `rapidocr-rec` 1.2.3; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 4 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1362-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `00185c1107a2f0ca57f2ecd021fa0d3c20d86525` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 20 | 370 | 55.9% [26.8, 86.7] | 74.3% | 0.0% [0.0, 0.0] | 14.9% | 64.9% | 63.7% | 3.51% |
| digital reference | 20 | 370 | 87.8% [81.1, 93.1] | 97.9% | 0.0% [0.0, 0.0] | 6.8% | 83.8% | 93.5% | 2.70% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +31.9 [+5.0, +57.4] | +0.0 [+0.0, +0.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 55.9% [26.8, 86.7] | n/a | 87.8% | n/a | n/a | 14.9% | 3.5% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 155 | 61.3% | 79.2% |
| full pipeline | name | 140 | 34.3% | 68.6% |
| full pipeline | rank | 75 | 85.3% | 84.4% |
| digital reference | amount | 155 | 100.0% | 100.0% |
| digital reference | name | 140 | 85.7% | 97.8% |
| digital reference | rank | 75 | 66.7% | 72.2% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 2.121

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 12.4 | 10 | 0.0% | 100.0% | 50.0% |
| 10 | 15.5 | 10 | 0.0% | 100.0% | 50.0% |
| 12 | 18.6 | 10 | 0.0% | 90.0% | 100.0% |
| 14 | 21.6 | 10 | 0.0% | 40.0% | 100.0% |
| 17 | 26.3 | 10 | 0.0% | 20.0% | 100.0% |
| 20 | 30.9 | 10 | 50.0% | 50.0% | 100.0% |
| 24 | 37.1 | 10 | 50.0% | 50.0% | 100.0% |
| 29 | 44.8 | 10 | 40.0% | 0.0% | 100.0% |
| 35 | 54.1 | 10 | 50.0% | 0.0% | 100.0% |
| 42 | 64.9 | 10 | 40.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 2.121 | none | none | n/a | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 5/10 | 5/10 | 4/10 | 5/10 | 4/10 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.593; ECE: 0.163; mean confidence correct 0.658 vs wrong 0.632
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 65.7% ; t=0.5: coverage 76.2%, accuracy 63.7% ; t=0.7: coverage 56.5%, accuracy 71.3% ; t=0.8: coverage 15.6%, accuracy 73.5% ; t=0.9: coverage 0.0%, accuracy n/a ; t=0.95: coverage 0.0%, accuracy n/a

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 7 / 9 / 10; per frame: 275 / 323 / 354
- Peak RSS (process tree, sampled): 593 MB; largest child: 1233 MB; CPU 2.77 core-equivalents; wall 10s; GPU not used
- rapidocr-rec load 0.65s +8 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
