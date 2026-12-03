## Confidence calibration: v1_sim_dev_rapidocr-rec (rapidocr-rec, pipeline)

**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**

4431 non-missing reads, base accuracy 91.8%, 12 fixture clusters, 4 grouped folds (out-of-fold predictions). Threshold for the 99.0% target is chosen on the training folds and applied to the held-out fold. Brier x1000.

| method | ECE | Brier [95% CI] | vs raw [95% CI] | NLL | AUROC | coverage at 99.0% target | accepted accuracy |
|---|---|---|---|---|---|---|---|
| raw | 0.212 | 149.8 [137.5, 162.2] | +0.0 [+0.0, +0.0] | 0.468 | 0.555 | 0.2% [0.0, 0.4] | 88.9% [76.9, 100.0] |
| hist10 | 0.015 | 72.4 [59.3, 87.8] | -77.4 [-86.6, -68.7] | 0.270 | 0.639 | 0.0% [0.0, 0.0] | n/a |
| platt | 0.001 | 75.5 [60.8, 92.5] | -74.3 [-83.1, -65.7] | 0.286 | 0.386 | 0.1% [0.0, 0.3] | 80.0% [75.0, 100.0] |
| isotonic | 0.007 | 74.9 [60.0, 92.4] | -75.0 [-83.8, -66.0] | 0.287 | 0.541 | 0.4% [0.1, 0.9] | 88.2% [50.0, 100.0] |
| platt_per_kind | 0.012 | 58.7 [47.3, 71.6] | -91.1 [-99.2, -81.7] | 0.207 | 0.854 | 60.8% [58.9, 62.9] | 98.5% [97.4, 99.3] |
| isotonic_per_kind | 0.013 | 59.0 [47.4, 71.9] | -90.8 [-100.0, -80.0] | 0.216 | 0.853 | 60.1% [58.1, 62.2] | 98.5% [97.4, 99.3] |
| logistic_features | 0.011 | 52.7 [42.3, 65.3] | -97.1 [-105.6, -87.9] | 0.186 | 0.890 | 66.1% [64.0, 68.4] | 98.5% [97.2, 99.4] |

Selection deferred: these fits are on simulated frames. Choose on physical train/val sessions.
