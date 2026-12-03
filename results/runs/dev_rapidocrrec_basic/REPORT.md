# SIMULATED benchmark: rapidocr-rec/basic/dev

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

- Engine: `rapidocr-rec` 1.2.3 | preproc `basic`
- Machine: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39 (x86_64), 2 CPUs, 8.4 GB RAM. Latency and memory are for THIS machine, not the target M3.
- Commit: `None` dirty=True | config `e96f5cc26b63`

## Overall

| frames | fields | char acc | exact | complete record | missing | rejected | conf. incorrect | accepted exact |
|---|---|---|---|---|---|---|---|---|
| 264 | 4752 | 96.7% | 85.6% | 11.7% | 6.8% | 25.6% | 2.1% | 90.4% |

Latency per crop p50/p95/p99 (ms): 11.9 / 13.5 / 17.7; per frame: 210 / 255 / 286
Peak RSS (process tree sampled): 355 MB; engine load: 0.09s, +47 MB; CPU 1.17 core-equivalents; GPU: not used.

## By field type

| kind | n | char acc | exact |
|---|---|---|---|
| amount | 1848 | 99.1% | 96.1% |
| name | 1584 | 96.4% | 81.6% |
| rank | 1320 | 77.9% | 75.8% |

## By condition

| axis | condition | calib fail | char acc | exact | rec. complete | missing | conf. wrong | crop p50/p95 ms |
|---|---|---|---|---|---|---|---|---|
| clean | clean | 0.0% | 97.6% | 86.6% | 8.3% | 9.3% | 2.8% | 11/12 |
| tilt | tilt15 | 0.0% | 97.9% | 88.0% | 8.3% | 9.7% | 1.4% | 11/12 |
| tilt | tilt30 | 0.0% | 98.0% | 88.4% | 8.3% | 8.8% | 1.9% | 11/13 |
| tilt | tilt45 | 0.0% | 98.2% | 89.8% | 8.3% | 7.4% | 1.9% | 12/13 |
| glare | glare0.3 | 0.0% | 98.0% | 88.9% | 8.3% | 9.3% | 0.5% | 12/16 |
| glare | glare0.6 | 0.0% | 98.0% | 88.9% | 8.3% | 9.3% | 0.9% | 12/13 |
| glare | glare1.0 | 0.0% | 91.5% | 78.2% | 0.0% | 13.0% | 1.4% | 12/13 |
| moire | moire0.3 | 0.0% | 97.1% | 87.0% | 8.3% | 3.2% | 2.8% | 12/13 |
| moire | moire0.6 | 0.0% | 94.0% | 76.4% | 0.0% | 2.3% | 3.2% | 12/13 |
| moire | moire1.0 | 0.0% | 84.7% | 56.0% | 0.0% | 6.5% | 1.9% | 12/15 |
| blur | blur1.0 | 0.0% | 98.4% | 90.7% | 16.7% | 5.6% | 2.8% | 12/20 |
| blur | blur2.0 | 0.0% | 99.0% | 94.4% | 33.3% | 3.2% | 0.9% | 11/13 |
| blur | blur3.5 | 0.0% | 94.1% | 79.6% | 0.0% | 5.1% | 2.3% | 12/12 |
| exposure | ev-2.0 | 0.0% | 99.3% | 95.8% | 41.7% | 1.9% | 1.9% | 11/12 |
| exposure | ev-1.0 | 0.0% | 98.0% | 88.9% | 8.3% | 8.8% | 0.9% | 12/14 |
| exposure | ev+1.0 | 0.0% | 97.9% | 88.0% | 8.3% | 9.3% | 1.4% | 12/16 |
| jpeg | jpeg60 | 0.0% | 98.7% | 92.6% | 25.0% | 5.1% | 1.4% | 12/14 |
| jpeg | jpeg30 | 0.0% | 98.8% | 93.1% | 33.3% | 4.6% | 0.9% | 12/13 |
| jpeg | jpeg10 | 0.0% | 97.6% | 86.6% | 16.7% | 4.2% | 5.6% | 12/12 |
| smallscale | scale0.5 | 0.0% | 97.9% | 88.0% | 8.3% | 8.8% | 1.4% | 12/13 |
| smallscale | scale0.35 | 0.0% | 97.6% | 86.1% | 8.3% | 8.3% | 2.8% | 12/15 |
| smallscale | scale0.25 | 0.0% | 94.4% | 71.8% | 0.0% | 5.1% | 6.0% | 12/17 |

> SIMULATED degradations. Not physical-camera or GGPoker accuracy. Latency/memory are from this machine, not the target M3.