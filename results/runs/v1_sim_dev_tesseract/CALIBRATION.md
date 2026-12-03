## Confidence calibration: v1_sim_dev_tesseract (tesseract, pipeline)

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

4492 non-missing reads, base accuracy 90.4%, 12 fixture clusters, 4 grouped folds (out-of-fold predictions). Threshold for the 99.0% target is chosen on the training folds and applied to the held-out fold. Brier x1000.

| method | ECE | Brier [95% CI] | vs raw [95% CI] | NLL | AUROC | coverage at 99.0% target | accepted accuracy |
|---|---|---|---|---|---|---|---|
| raw | 0.049 | 56.5 [38.9, 76.0] | +0.0 [+0.0, +0.0] | 0.231 | 0.920 | 56.6% [53.1, 60.1] | 99.1% [98.4, 99.7] |
| hist10 | 0.009 | 53.4 [39.2, 70.4] | -3.1 [-6.7, +0.5] | 0.181 | 0.915 | 58.7% [55.5, 61.8] | 99.3% [98.7, 99.7] |
| platt | 0.050 | 59.2 [41.4, 80.0] | +2.6 [+1.3, +4.2] | 0.234 | 0.908 | 56.6% [53.1, 60.1] | 99.1% [98.4, 99.7] |
| isotonic | 0.012 | 51.0 [35.8, 68.7] | -5.5 [-8.3, -2.8] | 0.180 | 0.907 | 54.3% [51.0, 57.7] | 99.4% [98.8, 99.9] |
| platt_per_kind | 0.036 | 58.8 [42.0, 78.2] | +2.3 [-0.1, +4.5] | 0.205 | 0.919 | 67.1% [65.0, 69.5] | 99.2% [98.7, 99.6] |
| isotonic_per_kind | 0.022 | 50.8 [36.2, 66.9] | -5.7 [-9.7, -2.3] | 0.180 | 0.919 | 65.0% [62.8, 67.7] | 99.1% [98.6, 99.6] |
| logistic_features | 0.037 | 58.0 [41.8, 77.8] | +1.5 [-0.7, +3.4] | 0.222 | 0.916 | 66.7% [64.6, 69.1] | 99.0% [98.4, 99.5] |

Selection deferred: these fits are on simulated frames. Choose on physical train/val sessions.
