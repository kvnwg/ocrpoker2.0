## Confidence calibration: v1_sim_dev_ladder_rapidocr-rec (rapidocr-rec, pipeline)

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

1044 non-missing reads, base accuracy 65.9%, 6 fixture clusters, 4 grouped folds (out-of-fold predictions). Threshold for the 99.0% target is chosen on the training folds and applied to the held-out fold. Brier x1000.

| method | ECE | Brier [95% CI] | vs raw [95% CI] | NLL | AUROC | coverage at 99.0% target | accepted accuracy |
|---|---|---|---|---|---|---|---|
| raw | 0.170 | 148.7 [140.8, 155.2] | +0.0 [+0.0, +0.0] | 0.462 | 0.928 | 7.3% [1.1, 14.9] | 94.7% [89.6, 100.0] |
| hist10 | 0.034 | 92.3 [78.2, 108.0] | -56.4 [-70.6, -44.1] | 0.309 | 0.918 | 3.4% [0.0, 8.1] | 94.4% [91.7, 100.0] |
| platt | 0.021 | 87.1 [72.9, 101.5] | -61.6 [-77.3, -49.8] | 0.291 | 0.927 | 7.3% [1.1, 14.9] | 94.7% [89.6, 100.0] |
| isotonic | 0.029 | 89.8 [74.7, 105.8] | -58.9 [-74.8, -45.7] | 0.322 | 0.920 | 6.6% [1.2, 13.4] | 95.7% [91.8, 100.0] |
| platt_per_kind | 0.030 | 88.6 [74.6, 102.6] | -60.1 [-75.6, -48.5] | 0.298 | 0.922 | 7.5% [0.8, 16.1] | 94.9% [89.6, 100.0] |
| isotonic_per_kind | 0.032 | 90.0 [73.3, 107.2] | -58.7 [-78.7, -43.7] | 0.329 | 0.913 | 12.0% [6.2, 19.0] | 96.8% [94.1, 100.0] |
| logistic_features | 0.036 | 55.8 [41.9, 75.2] | -92.9 [-106.9, -77.3] | 0.199 | 0.969 | 26.9% [18.9, 36.1] | 98.6% [97.6, 100.0] |

Selection deferred: these fits are on simulated frames. Choose on physical train/val sessions.
