# a-pilot-0_video-hlg-sdr_applevision

**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**

- Engines: `applevision` macOS 27.0.1; route `None`; enhance `basic`; grammar `fixture-v1`; localizer `aruco`
- Policy: reject below 0.5, confident-incorrect at 0.8 or above, reject grammar-invalid: False
- Intervals: 95% percentile bootstrap over 9 fixture clusters (2000 resamples). Overlapping intervals mean the difference is not established.
- Machine: macOS-27.0.1-arm64-arm-64bit-Mach-O (arm64), 8 CPUs, 8.6 GB. Commit `119d94ea62bf24f855c74ce0153d5bb7bc458dff` dirty=True

## Accuracy by mode

| mode | frames | fields | exact match | char acc | complete record | missing | coverage | accepted exact | conf. incorrect |
|---|---|---|---|---|---|---|---|---|---|
| full pipeline | 45 | 840 | 4.2% [0.0, 12.8] | 4.1% | 0.0% [0.0, 0.0] | 95.7% | 4.3% | 97.2% | 0.12% |
| digital reference | 45 | 840 | 8.9% [0.0, 27.4] | 8.5% | 0.0% [0.0, 0.0] | 90.5% | 9.5% | 93.8% | 0.60% |

## Error budget (percentage points, paired bootstrap)

| loss | exact match | complete record |
|---|---|---|
| camera plus localization (reference to full pipeline) | +4.8 [+0.0, +14.6] | +0.0 [+0.0, +0.0] |

## By condition

| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |
|---|---|---|---|---|---|---|---|---|---|
| physical | video | 4.2% [0.0, 12.8] | n/a | 8.9% | n/a | n/a | 95.7% | 0.1% | 0.0% |

## By field kind

| mode | kind | n | exact | char acc |
|---|---|---|---|---|
| full pipeline | amount | 360 | 4.7% | 4.3% |
| full pipeline | name | 330 | 4.2% | 3.9% |
| full pipeline | rank | 150 | 2.7% | 4.4% |
| digital reference | amount | 360 | 9.7% | 8.9% |
| digital reference | name | 330 | 7.6% | 7.7% |
| digital reference | rank | 150 | 10.0% | 13.9% |

## Text-size ladder (full pipeline)

Camera px per canonical px (mean over frames): 0.708

| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |
|---|---|---|---|---|---|
| 8 | 4.1 | 30 | 0.0% | 100.0% | 0.0% |
| 10 | 5.2 | 30 | 0.0% | 100.0% | 0.0% |
| 12 | 6.2 | 30 | 0.0% | 100.0% | 0.0% |
| 14 | 7.2 | 30 | 0.0% | 100.0% | 0.0% |
| 17 | 8.8 | 30 | 0.0% | 100.0% | 0.0% |
| 20 | 10.3 | 30 | 0.0% | 100.0% | 0.0% |
| 24 | 12.4 | 30 | 0.0% | 100.0% | 0.0% |
| 29 | 15.0 | 30 | 0.0% | 100.0% | 0.0% |
| 35 | 18.1 | 30 | 0.0% | 100.0% | 0.0% |
| 42 | 21.7 | 30 | 0.0% | 100.0% | 0.0% |

### Smallest reliable text by condition

Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital reference at that size and every larger size (recognizer errors that also occur on clean crops do not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. Cells show correct / total for the full pipeline.

| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | em 8 | em 10 | em 12 | em 14 | em 17 | em 20 | em 24 | em 29 | em 35 | em 42 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| video | 0.708 | none | 8 | 4.1 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 |

## Confidence (full pipeline, non-missing reads)

- AUROC (confidence ranks correct above wrong): 0.500; ECE: 0.028; mean confidence correct 1.000 vs wrong 1.000
- Risk-coverage: t=0.0: coverage 100.0%, accuracy 97.2% ; t=0.5: coverage 100.0%, accuracy 97.2% ; t=0.7: coverage 100.0%, accuracy 97.2% ; t=0.8: coverage 100.0%, accuracy 97.2% ; t=0.9: coverage 100.0%, accuracy 97.2% ; t=0.95: coverage 100.0%, accuracy 97.2%

## Latency and resources (this machine, not the M3)

- Per crop (enhance + recognize) p50/p95/p99 ms: 4 / 14 / 24; per frame: 104 / 287 / 450
- Peak RSS (process tree, sampled): 193 MB; largest child: 279 MB; CPU 0.97 core-equivalents; wall 8s; GPU not used
- applevision load 0.00s +0 MB

> Physical iPhone photos of controlled display fixtures. Not GGPoker accuracy; valid only for the displays, cameras and setups recorded in this run.
