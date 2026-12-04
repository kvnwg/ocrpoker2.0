# Contrast-filter sweep: video-hlg-sdr (training split, exploration)

Exact match, full pipeline, 95% fixture-cluster bootstrap; difference vs `basic` paired by fixture.

| engine | filter | table exact | ladder exact | all exact | all minus basic, points |
|---|---|---|---|---|---|
| tesseract | none | 94.6% [92.0, 97.0] | 56.7% [53.0, 62.0] | 81.1% [68.9, 92.1] | -5.4 [-7.5, -3.4] |
| tesseract | basic | 98.7% [97.4, 99.6] | 64.3% [60.0, 68.0] | 86.4% [75.2, 95.9] | 0 |
| tesseract | stretch | 99.1% [97.6, 100.0] | 65.3% [63.0, 69.0] | 87.0% [76.0, 96.2] | +0.6 [-0.1, +1.4] |
| tesseract | clahe | 98.1% [96.3, 100.0] | 56.7% [44.0, 63.0] | 83.3% [69.5, 95.5] | -3.1 [-9.0, +0.8] |
| tesseract | otsu | 96.7% [94.4, 98.5] | 45.0% [40.0, 53.0] | 78.2% [61.5, 93.0] | -8.2 [-14.1, -2.8] |
| rapidocr-rec | none | 92.8% [88.1, 96.1] | 77.0% [77.0, 77.0] | 87.1% [81.5, 92.8] | +8.6 [+4.4, +13.4] |
| rapidocr-rec | basic | 88.3% [80.9, 93.9] | 61.0% [54.0, 68.0] | 78.6% [68.7, 88.1] | 0 |
| rapidocr-rec | stretch | 89.4% [84.1, 94.6] | 63.7% [54.0, 72.0] | 80.2% [70.6, 89.3] | +1.7 [-1.3, +4.9] |
| rapidocr-rec | clahe | 87.0% [81.3, 92.8] | 61.7% [53.0, 67.0] | 78.0% [68.8, 87.0] | -0.6 [-3.5, +2.1] |
| rapidocr-rec | otsu | 86.3% [82.0, 90.4] | 38.0% [31.0, 48.0] | 69.0% [53.4, 84.1] | -9.5 [-18.1, -2.0] |
