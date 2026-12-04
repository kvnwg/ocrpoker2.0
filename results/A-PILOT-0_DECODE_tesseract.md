# Paired comparison: a-pilot-0_video-hlg-sdr_tesseract vs a-pilot-0_video_tesseract

- a-pilot-0_video-hlg-sdr_tesseract: run `a-pilot-0_video-hlg-sdr_tesseract`
- a-pilot-0_video_tesseract: run `a-pilot-0_video_tesseract`
- Mode: pipeline. Paired by fixture: only cards present in both arms count. 95% percentile bootstrap over fixture clusters (2000 resamples), the same resamples for both arms. Overlapping intervals or a difference interval that includes 0 means: not established.

## All cards (9 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_video_tesseract | a-pilot-0_video-hlg-sdr_tesseract minus a-pilot-0_video_tesseract, points |
|---|---|---|---|
| exact match | 86.4% [75.2, 95.9] | 71.9% [56.4, 87.0] | +14.5 [+9.5, +20.6] |
| character accuracy | 88.7% [80.2, 97.4] | 74.2% [60.0, 90.5] | +14.5 [+7.6, +20.9] |
| complete record | 51.1% [24.4, 77.8] | 11.1% [0.0, 24.4] | +40.0 [+17.8, +62.2] |
| missing | 7.3% [1.0, 15.1] | 13.9% [3.7, 26.2] | -6.7 [-11.0, -2.6] |
| frames / fields | 45 / 840 | 45 / 840 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact | a-pilot-0_video_tesseract frames | a-pilot-0_video_tesseract exact |
|---|---|---|---|---|
| ladder:0 | 5 | 68/100 | 5 | 54/100 |
| ladder:1 | 5 | 65/100 | 5 | 30/100 |
| ladder:2 | 5 | 60/100 | 5 | 40/100 |
| table:0 | 5 | 86/90 | 5 | 79/90 |
| table:1 | 5 | 90/90 | 5 | 82/90 |
| table:2 | 5 | 89/90 | 5 | 77/90 |
| table:3 | 5 | 90/90 | 5 | 87/90 |
| table:4 | 5 | 89/90 | 5 | 74/90 |
| table:5 | 5 | 89/90 | 5 | 81/90 |

## Table cards (6 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_video_tesseract | a-pilot-0_video-hlg-sdr_tesseract minus a-pilot-0_video_tesseract, points |
|---|---|---|---|
| exact match | 98.7% [97.4, 99.6] | 88.9% [85.4, 92.8] | +9.8 [+6.5, +13.3] |
| character accuracy | 99.8% [99.5, 99.9] | 93.0% [90.0, 96.3] | +6.8 [+3.5, +9.7] |
| complete record | 76.7% [53.3, 93.3] | 16.7% [3.3, 36.7] | +60.0 [+33.3, +80.0] |
| missing | 0.2% [0.0, 0.6] | 3.1% [0.9, 5.6] | -3.0 [-5.6, -0.4] |
| frames / fields | 30 / 540 | 30 / 540 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact | a-pilot-0_video_tesseract frames | a-pilot-0_video_tesseract exact |
|---|---|---|---|---|
| table:0 | 5 | 86/90 | 5 | 79/90 |
| table:1 | 5 | 90/90 | 5 | 82/90 |
| table:2 | 5 | 89/90 | 5 | 77/90 |
| table:3 | 5 | 90/90 | 5 | 87/90 |
| table:4 | 5 | 89/90 | 5 | 74/90 |
| table:5 | 5 | 89/90 | 5 | 81/90 |

## Ladder cards (3 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_video_tesseract | a-pilot-0_video-hlg-sdr_tesseract minus a-pilot-0_video_tesseract, points |
|---|---|---|---|
| exact match | 64.3% [60.0, 68.0] | 41.3% [30.0, 54.0] | +23.0 [+14.0, +35.0] |
| character accuracy | 74.9% [69.0, 84.4] | 50.7% [36.9, 66.2] | +24.2 [+18.2, +32.1] |
| complete record | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | +0.0 [+0.0, +0.0] |
| missing | 20.0% [8.0, 26.0] | 33.3% [13.0, 45.0] | -13.3 [-19.0, -5.0] |
| frames / fields | 15 / 300 | 15 / 300 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact | a-pilot-0_video_tesseract frames | a-pilot-0_video_tesseract exact |
|---|---|---|---|---|
| ladder:0 | 5 | 68/100 | 5 | 54/100 |
| ladder:1 | 5 | 65/100 | 5 | 30/100 |
| ladder:2 | 5 | 60/100 | 5 | 40/100 |

Smallest reliable ladder size (exact >= 95% at that size and all larger): a-pilot-0_video-hlg-sdr_tesseract 29, a-pilot-0_video_tesseract None.

| size (em) | 8 | 10 | 12 | 14 | 17 | 20 | 24 | 29 | 35 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| a-pilot-0_video-hlg-sdr_tesseract | 0/30 | 1/30 | 12/30 | 22/30 | 25/30 | 20/30 | 23/30 | 30/30 | 30/30 | 30/30 |
| a-pilot-0_video_tesseract | 0/30 | 0/30 | 0/30 | 0/30 | 9/30 | 15/30 | 22/30 | 22/30 | 28/30 | 28/30 |

