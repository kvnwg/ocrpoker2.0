## Confidence calibration: v1_sim_dev_tesseract-wl (tesseract+wl, pipeline)

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

4363 non-missing reads, base accuracy 92.9%, 12 fixture clusters, 4 grouped folds (out-of-fold predictions). Threshold for the 99.0% target is chosen on the training folds and applied to the held-out fold. Brier x1000.

| method | ECE | Brier [95% CI] | vs raw [95% CI] | NLL | AUROC | coverage at 99.0% target | accepted accuracy |
|---|---|---|---|---|---|---|---|
| raw | 0.064 | 52.4 [37.1, 69.7] | +0.0 [+0.0, +0.0] | 0.313 | 0.941 | 85.0% [82.5, 87.5] | 98.8% [97.7, 99.6] |
| hist10 | 0.015 | 42.7 [33.1, 56.3] | -9.7 [-16.2, -3.5] | 0.142 | 0.927 | 81.4% [78.8, 83.8] | 99.2% [98.7, 99.7] |
| platt | 0.023 | 53.6 [41.5, 70.1] | +1.3 [-5.2, +6.9] | 0.192 | 0.921 | 85.0% [82.5, 87.5] | 98.8% [97.7, 99.6] |
| isotonic | 0.010 | 41.4 [31.1, 55.1] | -11.0 [-16.7, -5.1] | 0.141 | 0.930 | 84.1% [81.7, 86.8] | 99.0% [98.1, 99.7] |
| platt_per_kind | 0.031 | 45.6 [34.2, 61.1] | -6.8 [-14.0, -0.3] | 0.171 | 0.919 | 82.6% [79.6, 85.7] | 98.6% [97.2, 99.6] |
| isotonic_per_kind | 0.010 | 38.5 [28.2, 52.3] | -13.9 [-20.1, -7.8] | 0.135 | 0.940 | 85.4% [83.1, 87.8] | 99.0% [98.0, 99.7] |
| logistic_features | 0.025 | 50.2 [38.3, 67.1] | -2.2 [-9.3, +3.9] | 0.180 | 0.903 | 82.8% [80.5, 85.5] | 98.8% [97.3, 99.7] |

Selection deferred: these fits are on simulated frames. Choose on physical train/val sessions.
