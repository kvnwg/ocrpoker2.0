## Confidence calibration: v1_sim_dev_ladder_tesseract-wl (tesseract+wl, pipeline)

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

937 non-missing reads, base accuracy 61.3%, 6 fixture clusters, 4 grouped folds (out-of-fold predictions). Threshold for the 99.0% target is chosen on the training folds and applied to the held-out fold. Brier x1000.

| method | ECE | Brier [95% CI] | vs raw [95% CI] | NLL | AUROC | coverage at 99.0% target | accepted accuracy |
|---|---|---|---|---|---|---|---|
| raw | 0.067 | 73.7 [66.5, 81.5] | +0.0 [+0.0, +0.0] | 0.293 | 0.965 | 38.2% [35.9, 41.4] | 98.9% [97.4, 100.0] |
| hist10 | 0.028 | 73.3 [64.7, 82.3] | -0.4 [-3.8, +2.9] | 0.245 | 0.958 | 37.6% [35.9, 39.5] | 99.1% [98.1, 100.0] |
| platt | 0.068 | 75.4 [68.2, 83.0] | +1.7 [+0.8, +2.8] | 0.296 | 0.962 | 38.2% [35.9, 41.4] | 98.9% [97.4, 100.0] |
| isotonic | 0.021 | 72.6 [67.3, 78.9] | -1.1 [-4.6, +2.2] | 0.243 | 0.959 | 33.4% [29.0, 39.1] | 98.7% [97.3, 100.0] |
| platt_per_kind | 0.063 | 76.8 [68.5, 85.1] | +3.0 [-1.5, +9.2] | 0.269 | 0.956 | 11.1% [2.2, 25.7] | 95.2% [93.6, 100.0] |
| isotonic_per_kind | 0.022 | 72.1 [64.7, 79.6] | -1.6 [-5.3, +2.7] | 0.255 | 0.959 | 35.3% [30.0, 41.9] | 97.9% [95.7, 99.7] |
| logistic_features | 0.054 | 73.6 [66.0, 81.1] | -0.1 [-3.8, +4.2] | 0.281 | 0.955 | 26.5% [25.5, 27.5] | 99.2% [98.4, 100.0] |

Selection deferred: these fits are on simulated frames. Choose on physical train/val sessions.
