# a-pilot-0_video-hlg-sdr_crnn-poc

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `crnn-poc` crnn-poc 2026-12-04 15:15; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: Linux-6.18.44-fc-v1252-x86_64-with-glibc2.39 (x86_64), 4 CPUs, 16.9 GB. Commit `0bfe8430339be7411b5f859f2370bd3fd9c4601d` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 45 | 840 | 76.4% [63.0, 89.0] | 89.6% | 26.7% [4.4, 55.6] | 0.0% | 85.7% | 88.2% | 3.21% |
| digital reference | 45 | 840 | 91.7% [85.2, 97.6] | 97.8% | 44.4% [11.1, 77.8] | 0.0% | 95.8% | 95.0% | 2.98% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +15.2 [+3.1, +27.3] | +17.8 [-22.2, +55.6] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 76.4% [63.0, 89.0] | n/a | 91.7% | n/a | n/a | 0.0% | 3.2% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 360 | 83.6% | 93.2% |
| full pipeline | name | 330 | 58.8% | 85.4% |
| full pipeline | rank | 150 | 98.0% | 98.3% |
| digital reference | amount | 360 | 97.2% | 99.6% |
| digital reference | name | 330 | 81.8% | 95.8% |
| digital reference | rank | 150 | 100.0% | 100.0% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 0.708

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 4.1 | 30 | 3.3% | 0.0% | 16.7% |
| 10 | 5.2 | 30 | 33.3% | 0.0% | 50.0% |
| 12 | 6.2 | 30 | 33.3% | 0.0% | 66.7% |
| 14 | 7.2 | 30 | 33.3% | 0.0% | 83.3% |
| 17 | 8.8 | 30 | 63.3% | 0.0% | 83.3% |
| 20 | 10.3 | 30 | 66.7% | 0.0% | 100.0% |
| 24 | 12.4 | 30 | 86.7% | 0.0% | 100.0% |
| 29 | 15.0 | 30 | 86.7% | 0.0% | 100.0% |
| 35 | 18.1 | 30 | 96.7% | 0.0% | 100.0% |
| 42 | 21.7 | 30 | 100.0% | 0.0% | 100.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 0.708 | 35 | 35 | 18.1 | 1/30 | 10/30 | 10/30 | 10/30 | 19/30 | 20/30 | 26/30 | 26/30 | 29/30 | 30/30 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.961; ECE: 0.075; mean confidence correct 0.942 vs wrong 0.501
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 76.4% ; t=0.5: coverage 85.7%, accuracy 88.2% ; t=0.7: coverage 74.5%, accuracy 94.6% ; t=0.8: coverage 71.0%, accuracy 95.5% ; t=0.9: coverage 66.1%, accuracy 97.8% ; t=0.95: coverage 59.4%, accuracy 99.2%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 154 / 1847 / 1925; per frame: 10601 / 28046 / 28864
- Peak RSS (process tree, sampled): 479 MB; largest child: 422 MB; CPU 1.97 core-equivalents; wall 662s; GPU not used
- crnn-poc load 0.16s +5 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
