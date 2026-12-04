# Paired comparison: a-pilot-0_video-hlg-sdr_crnn-poc vs a-pilot-0_video-hlg-sdr_tesseract

- a-pilot-0_video-hlg-sdr_crnn-poc: run `a-pilot-0_video-hlg-sdr_crnn-poc`, condition `video`
- a-pilot-0_video-hlg-sdr_tesseract: run `a-pilot-0_video-hlg-sdr_tesseract`, condition `video`
- Mode: pipeline. Paired by fixture: only cards present in both arms count. 95% percentile bootstrap over fixture clusters (2000 resamples), the same resamples for both arms. Overlapping intervals or a difference interval that includes 0 means: not established.

## All cards (5 fixtures)

| metric | a-pilot-0_video-hlg-sdr_crnn-poc | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_video-hlg-sdr_crnn-poc minus a-pilot-0_video-hlg-sdr_tesseract, points |
|---|---|---|---|
| exact match | 61.3% [49.0, 72.4] | 83.6% [68.2, 99.3] | -22.3 [-27.4, -14.7] |
| character accuracy | 82.9% [77.3, 91.4] | 84.5% [73.7, 99.9] | -1.6 [-9.1, +3.8] |
| complete record | 0.0% [0.0, 0.0] | 52.0% [16.0, 88.0] | -52.0 [-88.0, -16.0] |
| missing | 0.0% [0.0, 0.0] | 11.3% [0.2, 21.4] | -11.3 [-21.4, -0.2] |
| frames / fields | 25 / 470 | 25 / 470 | |

| fixture | a-pilot-0_video-hlg-sdr_crnn-poc frames | a-pilot-0_video-hlg-sdr_crnn-poc exact | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact |
|---|---|---|---|---|
| ladder:1 | 5 | 41/100 | 5 | 65/100 |
| ladder:2 | 5 | 52/100 | 5 | 60/100 |
| table:3 | 5 | 64/90 | 5 | 90/90 |
| table:4 | 5 | 66/90 | 5 | 89/90 |
| table:5 | 5 | 65/90 | 5 | 89/90 |

## Table cards (3 fixtures)

| metric | a-pilot-0_video-hlg-sdr_crnn-poc | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_video-hlg-sdr_crnn-poc minus a-pilot-0_video-hlg-sdr_tesseract, points |
|---|---|---|---|
| exact match | 72.2% [71.1, 73.3] | 99.3% [98.9, 100.0] | -27.0 [-28.9, -25.6] |
| character accuracy | 91.0% [89.2, 92.1] | 99.9% [99.8, 100.0] | -8.8 [-10.6, -7.7] |
| complete record | 0.0% [0.0, 0.0] | 86.7% [80.0, 100.0] | -86.7 [-100.0, -80.0] |
| missing | 0.0% [0.0, 0.0] | 0.4% [0.0, 1.1] | -0.4 [-1.1, +0.0] |
| frames / fields | 15 / 270 | 15 / 270 | |

| fixture | a-pilot-0_video-hlg-sdr_crnn-poc frames | a-pilot-0_video-hlg-sdr_crnn-poc exact | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact |
|---|---|---|---|---|
| table:3 | 5 | 64/90 | 5 | 90/90 |
| table:4 | 5 | 66/90 | 5 | 89/90 |
| table:5 | 5 | 65/90 | 5 | 89/90 |

## Ladder cards (2 fixtures)

| metric | a-pilot-0_video-hlg-sdr_crnn-poc | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_video-hlg-sdr_crnn-poc minus a-pilot-0_video-hlg-sdr_tesseract, points |
|---|---|---|---|
| exact match | 46.5% [41.0, 52.0] | 62.5% [60.0, 65.0] | -16.0 [-24.0, -8.0] |
| character accuracy | 75.4% [75.1, 75.6] | 70.1% [69.0, 71.3] | +5.2 [+4.3, +6.2] |
| complete record | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | +0.0 [+0.0, +0.0] |
| missing | 0.0% [0.0, 0.0] | 26.0% [26.0, 26.0] | -26.0 [-26.0, -26.0] |
| frames / fields | 10 / 200 | 10 / 200 | |

| fixture | a-pilot-0_video-hlg-sdr_crnn-poc frames | a-pilot-0_video-hlg-sdr_crnn-poc exact | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact |
|---|---|---|---|---|
| ladder:1 | 5 | 41/100 | 5 | 65/100 |
| ladder:2 | 5 | 52/100 | 5 | 60/100 |

Smallest reliable ladder size (exact >= 95% at that size and all larger): a-pilot-0_video-hlg-sdr_crnn-poc 35, a-pilot-0_video-hlg-sdr_tesseract 29.

| size (em) | 8 | 10 | 12 | 14 | 17 | 20 | 24 | 29 | 35 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| a-pilot-0_video-hlg-sdr_crnn-poc | 0/20 | 0/20 | 0/20 | 3/20 | 9/20 | 10/20 | 16/20 | 16/20 | 19/20 | 20/20 |
| a-pilot-0_video-hlg-sdr_tesseract | 0/20 | 0/20 | 3/20 | 12/20 | 17/20 | 15/20 | 18/20 | 20/20 | 20/20 | 20/20 |

