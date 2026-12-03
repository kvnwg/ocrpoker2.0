# SIMULATED benchmark: tesseract/basic/dev

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

- Engine: `tesseract` 5.3.4 | preproc `basic`
- Machine: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39 (x86_64), 2 CPUs, 8.4 GB RAM. Latency and memory are for THIS machine, not the target M3.
- Commit: `None` dirty=True | config `0d48285d5e9c`

## Overall

| frames | fields | char acc | exact | complete record | missing | rejected | conf. incorrect | accepted exact |
|---|---|---|---|---|---|---|---|---|
| 264 | 4752 | 91.3% | 85.3% | 29.2% | 8.2% | 14.8% | 1.2% | 96.7% |

Latency per crop p50/p95/p99 (ms): 72.6 / 87.9 / 110.3; per frame: 1369 / 1465 / 1527
Peak RSS (process tree sampled): 512 MB; engine load: 0.00s, +0 MB; CPU 1.09 core-equivalents; GPU: not used.

## By field type

| kind | n | char acc | exact |
|---|---|---|---|
| amount | 1848 | 91.4% | 86.1% |
| name | 1584 | 92.0% | 84.8% |
| rank | 1320 | 85.7% | 84.7% |

## By condition

| axis | condition | calib fail | char acc | exact | rec. complete | missing | conf. wrong | crop p50/p95 ms |
|---|---|---|---|---|---|---|---|---|
| clean | clean | 0.0% | 99.2% | 96.8% | 50.0% | 1.9% | 0.5% | 71/84 |
| tilt | tilt15 | 0.0% | 99.3% | 96.3% | 58.3% | 2.3% | 1.4% | 72/85 |
| tilt | tilt30 | 0.0% | 98.6% | 95.4% | 33.3% | 1.9% | 0.9% | 73/87 |
| tilt | tilt45 | 0.0% | 98.3% | 94.4% | 33.3% | 3.7% | 0.0% | 72/87 |
| glare | glare0.3 | 0.0% | 99.4% | 96.8% | 50.0% | 1.9% | 0.9% | 73/87 |
| glare | glare0.6 | 0.0% | 92.8% | 89.4% | 25.0% | 4.6% | 1.4% | 71/88 |
| glare | glare1.0 | 0.0% | 84.9% | 79.2% | 0.0% | 10.2% | 1.4% | 71/88 |
| moire | moire0.3 | 0.0% | 95.9% | 88.4% | 0.0% | 3.7% | 0.9% | 74/85 |
| moire | moire0.6 | 0.0% | 96.4% | 85.6% | 0.0% | 4.2% | 1.9% | 73/92 |
| moire | moire1.0 | 0.0% | 69.9% | 48.6% | 0.0% | 28.7% | 2.8% | 74/90 |
| blur | blur1.0 | 0.0% | 99.8% | 98.6% | 75.0% | 0.9% | 0.0% | 71/83 |
| blur | blur2.0 | 0.0% | 88.9% | 79.2% | 0.0% | 13.9% | 1.4% | 74/102 |
| blur | blur3.5 | 0.0% | 6.3% | 11.6% | 0.0% | 75.0% | 0.0% | 71/88 |
| exposure | ev-2.0 | 0.0% | 98.9% | 95.8% | 50.0% | 2.3% | 1.4% | 74/94 |
| exposure | ev-1.0 | 0.0% | 99.3% | 96.3% | 41.7% | 2.3% | 0.9% | 73/82 |
| exposure | ev+1.0 | 0.0% | 99.6% | 97.7% | 58.3% | 1.4% | 0.0% | 74/88 |
| jpeg | jpeg60 | 0.0% | 98.3% | 93.1% | 16.7% | 5.1% | 1.4% | 72/81 |
| jpeg | jpeg30 | 0.0% | 98.6% | 94.0% | 33.3% | 2.3% | 0.9% | 75/95 |
| jpeg | jpeg10 | 0.0% | 99.3% | 95.8% | 33.3% | 3.2% | 0.9% | 75/85 |
| smallscale | scale0.5 | 0.0% | 98.6% | 96.3% | 58.3% | 2.8% | 0.0% | 74/88 |
| smallscale | scale0.35 | 0.0% | 98.7% | 92.6% | 25.0% | 2.8% | 1.9% | 71/82 |
| smallscale | scale0.25 | 0.0% | 88.5% | 54.6% | 0.0% | 5.1% | 6.5% | 72/87 |

> SIMULATED degradations. Not physical-camera or GGPoker accuracy. Latency/memory are from this machine, not the target M3.