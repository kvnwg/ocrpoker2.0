# desk-dry-0_video-hlg-sdr_rapidocr-rec

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `rapidocr-rec` 1.2.3; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 4 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1300-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `64f6968c358f36055f920a60985c520d43d69b2e` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 20 | 370 | 67.8% [41.3, 88.9] | 79.8% | 0.0% [0.0, 0.0] | 11.9% | 70.3% | 77.3% | 2.97% |
| digital reference | 20 | 370 | 87.8% [81.1, 93.1] | 97.9% | 0.0% [0.0, 0.0] | 6.8% | 83.8% | 93.5% | 2.70% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +20.0 [-0.3, +49.5] | +0.0 [+0.0, +0.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 67.8% [41.3, 88.9] | n/a | 87.8% | n/a | n/a | 11.9% | 3.0% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 155 | 73.5% | 85.7% |
| full pipeline | name | 140 | 51.4% | 73.2% |
| full pipeline | rank | 75 | 86.7% | 88.9% |
| digital reference | amount | 155 | 100.0% | 100.0% |
| digital reference | name | 140 | 85.7% | 97.8% |
| digital reference | rank | 75 | 66.7% | 72.2% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 1.204

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 7.0 | 10 | 0.0% | 100.0% | 50.0% |
| 10 | 8.8 | 10 | 0.0% | 100.0% | 50.0% |
| 12 | 10.5 | 10 | 0.0% | 90.0% | 100.0% |
| 14 | 12.3 | 10 | 0.0% | 50.0% | 100.0% |
| 17 | 14.9 | 10 | 0.0% | 0.0% | 100.0% |
| 20 | 17.6 | 10 | 50.0% | 0.0% | 100.0% |
| 24 | 21.1 | 10 | 30.0% | 0.0% | 100.0% |
| 29 | 25.5 | 10 | 50.0% | 0.0% | 100.0% |
| 35 | 30.7 | 10 | 50.0% | 0.0% | 100.0% |
| 42 | 36.9 | 10 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 1.204 | 42 | 42 | 36.9 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 5/10 | 3/10 | 5/10 | 5/10 | 10/10 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.586; ECE: 0.104; mean confidence correct 0.685 vs wrong 0.635
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 77.0% ; t=0.5: coverage 79.8%, accuracy 77.3% ; t=0.7: coverage 63.5%, accuracy 77.8% ; t=0.8: coverage 20.9%, accuracy 83.8% ; t=0.9: coverage 0.0%, accuracy n/a ; t=0.95: coverage 0.0%, accuracy n/a

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 5 / 6 / 7; per frame: 137 / 163 / 177
- Peak RSS (process tree, sampled): 306 MB; largest child: 424 MB; CPU 3.39 core-equivalents; wall 4s; GPU not used
- rapidocr-rec load 0.70s +8 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
