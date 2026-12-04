# Contrast-filter sweep: video-opencv (training split, exploration)

Exact match, full pipeline, 95% fixture-cluster bootstrap; difference vs `basic` paired by fixture.

| engine | filter | table exact | ladder exact | all exact | all minus basic, points |
|---|---|---|---|---|---|
| tesseract | none | 82.4% [75.7, 90.2] | 32.3% [20.0, 54.0] | 64.5% [46.7, 80.9] | -7.4 [-12.4, -2.4] |
| tesseract | basic | 88.9% [85.4, 92.8] | 41.3% [30.0, 54.0] | 71.9% [56.4, 87.0] | 0 |
| tesseract | stretch | 89.6% [85.2, 94.4] | 41.7% [30.0, 56.0] | 72.5% [56.8, 87.8] | +0.6 [-0.6, +2.4] |
| tesseract | clahe | 90.6% [87.4, 93.7] | 33.0% [22.0, 51.0] | 70.0% [50.9, 87.8] | -1.9 [-6.0, +2.0] |
| tesseract | otsu | 83.0% [74.3, 91.7] | 27.3% [15.0, 45.0] | 63.1% [44.5, 80.9] | -8.8 [-13.3, -4.1] |
| rapidocr-rec | none | 87.6% [81.7, 93.3] | 44.3% [36.0, 57.0] | 72.1% [57.8, 86.0] | +10.0 [+5.6, +14.6] |
| rapidocr-rec | basic | 78.0% [71.9, 84.3] | 33.7% [27.0, 43.0] | 62.1% [47.7, 76.4] | 0 |
| rapidocr-rec | stretch | 76.1% [70.2, 81.5] | 33.3% [28.0, 40.0] | 60.8% [46.9, 74.4] | -1.3 [-2.9, +0.7] |
| rapidocr-rec | clahe | 78.9% [75.0, 83.3] | 32.7% [27.0, 41.0] | 62.4% [47.5, 76.7] | +0.2 [-1.9, +2.7] |
| rapidocr-rec | otsu | 70.7% [62.8, 78.9] | 22.3% [11.0, 40.0] | 53.5% [36.9, 69.3] | -8.7 [-13.7, -3.8] |
