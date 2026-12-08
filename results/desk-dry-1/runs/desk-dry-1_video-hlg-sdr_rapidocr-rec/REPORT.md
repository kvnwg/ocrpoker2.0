# desk-dry-1_video-hlg-sdr_rapidocr-rec

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `rapidocr-rec` 1.2.3; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 4 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1362-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `a020a3b1b2b89353e362a2dc2fa2d0837eb822d0` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 20 | 370 | 70.3% [43.8, 93.9] | 75.0% | 0.0% [0.0, 0.0] | 15.1% | 63.8% | 85.2% | 1.35% |
| digital reference | 20 | 370 | 87.8% [81.1, 93.1] | 97.9% | 0.0% [0.0, 0.0] | 6.8% | 83.8% | 93.5% | 2.70% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +17.6 [-2.2, +47.2] | +0.0 [+0.0, +0.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 70.3% [43.8, 93.9] | n/a | 87.8% | n/a | n/a | 15.1% | 1.4% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 155 | 76.8% | 79.5% |
| full pipeline | name | 140 | 47.9% | 68.6% |
| full pipeline | rank | 75 | 98.7% | 98.9% |
| digital reference | amount | 155 | 100.0% | 100.0% |
| digital reference | name | 140 | 85.7% | 97.8% |
| digital reference | rank | 75 | 66.7% | 72.2% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 2.112

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 12.3 | 10 | 0.0% | 100.0% | 50.0% |
| 10 | 15.4 | 10 | 0.0% | 100.0% | 50.0% |
| 12 | 18.5 | 10 | 0.0% | 80.0% | 100.0% |
| 14 | 21.6 | 10 | 0.0% | 80.0% | 100.0% |
| 17 | 26.2 | 10 | 0.0% | 40.0% | 100.0% |
| 20 | 30.8 | 10 | 50.0% | 50.0% | 100.0% |
| 24 | 36.9 | 10 | 50.0% | 50.0% | 100.0% |
| 29 | 44.6 | 10 | 40.0% | 0.0% | 100.0% |
| 35 | 53.9 | 10 | 50.0% | 0.0% | 100.0% |
| 42 | 64.7 | 10 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 2.112 | 42 | 42 | 64.7 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 5/10 | 5/10 | 4/10 | 5/10 | 10/10 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.673; ECE: 0.180; mean confidence correct 0.685 vs wrong 0.596
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 82.8% ; t=0.5: coverage 75.2%, accuracy 85.2% ; t=0.7: coverage 63.4%, accuracy 88.9% ; t=0.8: coverage 25.2%, accuracy 93.7% ; t=0.9: coverage 0.0%, accuracy n/a ; t=0.95: coverage 0.0%, accuracy n/a

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 8 / 10 / 11; per frame: 301 / 345 / 356
- Peak RSS (process tree, sampled): 595 MB; largest child: 1281 MB; CPU 2.82 core-equivalents; wall 10s; GPU not used
- rapidocr-rec load 0.70s +8 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
