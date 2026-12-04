# Paired comparison: a-pilot-0_video-hlg-sdr_crnn-poc vs a-pilot-0_video-hlg-sdr_tesseract

- a-pilot-0_video-hlg-sdr_crnn-poc: run `a-pilot-0_video-hlg-sdr_crnn-poc`, condition `video`
- a-pilot-0_video-hlg-sdr_tesseract: run `a-pilot-0_video-hlg-sdr_tesseract`, condition `video`
- Mode: pipeline. Paired by fixture: only cards present in both arms count. 95% percentile bootstrap over fixture clusters (2000 resamples), the same resamples for both arms. Overlapping intervals or a difference interval that includes 0 means: not established.

## All cards (5 fixtures)

| metric | a-pilot-0_video-hlg-sdr_crnn-poc | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_video-hlg-sdr_crnn-poc minus a-pilot-0_video-hlg-sdr_tesseract, points |
|---|---|---|---|
| exact match | 43.4% [37.1, 49.6] | 83.6% [68.2, 99.3] | -40.2 [-52.2, -28.3] |
| character accuracy | 63.4% [56.1, 73.1] | 84.5% [73.7, 99.9] | -21.1 [-28.0, -16.0] |
| complete record | 0.0% [0.0, 0.0] | 52.0% [16.0, 88.0] | -52.0 [-88.0, -16.0] |
| missing | 4.3% [1.1, 7.4] | 11.3% [0.2, 21.4] | -7.0 [-16.1, +2.0] |
| frames / fields | 25 / 470 | 25 / 470 | |

| fixture | a-pilot-0_video-hlg-sdr_crnn-poc frames | a-pilot-0_video-hlg-sdr_crnn-poc exact | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact |
|---|---|---|---|---|
| ladder:1 | 5 | 32/100 | 5 | 65/100 |
| ladder:2 | 5 | 42/100 | 5 | 60/100 |
| table:3 | 5 | 45/90 | 5 | 90/90 |
| table:4 | 5 | 37/90 | 5 | 89/90 |
| table:5 | 5 | 48/90 | 5 | 89/90 |

## Table cards (3 fixtures)

| metric | a-pilot-0_video-hlg-sdr_crnn-poc | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_video-hlg-sdr_crnn-poc minus a-pilot-0_video-hlg-sdr_tesseract, points |
|---|---|---|---|
| exact match | 48.1% [41.1, 53.3] | 99.3% [98.9, 100.0] | -51.1 [-57.8, -45.6] |
| character accuracy | 72.4% [69.0, 74.6] | 99.9% [99.8, 100.0] | -27.5 [-30.8, -25.2] |
| complete record | 0.0% [0.0, 0.0] | 86.7% [80.0, 100.0] | -86.7 [-100.0, -80.0] |
| missing | 1.9% [0.0, 5.6] | 0.4% [0.0, 1.1] | +1.5 [-1.1, +5.6] |
| frames / fields | 15 / 270 | 15 / 270 | |

| fixture | a-pilot-0_video-hlg-sdr_crnn-poc frames | a-pilot-0_video-hlg-sdr_crnn-poc exact | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact |
|---|---|---|---|---|
| table:3 | 5 | 45/90 | 5 | 90/90 |
| table:4 | 5 | 37/90 | 5 | 89/90 |
| table:5 | 5 | 48/90 | 5 | 89/90 |

## Ladder cards (2 fixtures)

| metric | a-pilot-0_video-hlg-sdr_crnn-poc | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_video-hlg-sdr_crnn-poc minus a-pilot-0_video-hlg-sdr_tesseract, points |
|---|---|---|---|
| exact match | 37.0% [32.0, 42.0] | 62.5% [60.0, 65.0] | -25.5 [-33.0, -18.0] |
| character accuracy | 55.1% [52.4, 57.8] | 70.1% [69.0, 71.3] | -15.1 [-16.5, -13.5] |
| complete record | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | +0.0 [+0.0, +0.0] |
| missing | 7.5% [5.0, 10.0] | 26.0% [26.0, 26.0] | -18.5 [-21.0, -16.0] |
| frames / fields | 10 / 200 | 10 / 200 | |

| fixture | a-pilot-0_video-hlg-sdr_crnn-poc frames | a-pilot-0_video-hlg-sdr_crnn-poc exact | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact |
|---|---|---|---|---|
| ladder:1 | 5 | 32/100 | 5 | 65/100 |
| ladder:2 | 5 | 42/100 | 5 | 60/100 |

Smallest reliable ladder size (exact >= 95% at that size and all larger): a-pilot-0_video-hlg-sdr_crnn-poc None, a-pilot-0_video-hlg-sdr_tesseract 29.

| size (em) | 8 | 10 | 12 | 14 | 17 | 20 | 24 | 29 | 35 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| a-pilot-0_video-hlg-sdr_crnn-poc | 0/20 | 0/20 | 0/20 | 0/20 | 8/20 | 10/20 | 8/20 | 17/20 | 16/20 | 15/20 |
| a-pilot-0_video-hlg-sdr_tesseract | 0/20 | 0/20 | 3/20 | 12/20 | 17/20 | 15/20 | 18/20 | 20/20 | 20/20 | 20/20 |

