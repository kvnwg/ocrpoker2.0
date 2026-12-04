# Paired comparison: a-pilot-0_video-hlg-sdr_tesseract-wl vs a-pilot-0_video_tesseract-wl

- a-pilot-0_video-hlg-sdr_tesseract-wl: run `a-pilot-0_video-hlg-sdr_tesseract-wl`
- a-pilot-0_video_tesseract-wl: run `a-pilot-0_video_tesseract-wl`
- Mode: pipeline. Paired by fixture: only cards present in both arms count. 95% percentile bootstrap over fixture clusters (2000 resamples), the same resamples for both arms. Overlapping intervals or a difference interval that includes 0 means: not established.

## All cards (9 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract-wl | a-pilot-0_video_tesseract-wl | a-pilot-0_video-hlg-sdr_tesseract-wl minus a-pilot-0_video_tesseract-wl, points |
|---|---|---|---|
| exact match | 85.6% [74.3, 95.1] | 69.6% [52.7, 85.7] | +16.0 [+10.1, +22.8] |
| character accuracy | 87.9% [78.6, 97.4] | 71.5% [55.7, 90.0] | +16.3 [+8.3, +23.4] |
| complete record | 44.4% [22.2, 68.9] | 8.9% [0.0, 17.8] | +35.6 [+15.6, +57.8] |
| missing | 8.3% [1.6, 16.4] | 16.2% [5.2, 29.3] | -7.9 [-13.3, -3.1] |
| frames / fields | 45 / 840 | 45 / 840 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract-wl frames | a-pilot-0_video-hlg-sdr_tesseract-wl exact | a-pilot-0_video_tesseract-wl frames | a-pilot-0_video_tesseract-wl exact |
|---|---|---|---|---|
| ladder:0 | 5 | 68/100 | 5 | 54/100 |
| ladder:1 | 5 | 62/100 | 5 | 26/100 |
| ladder:2 | 5 | 59/100 | 5 | 32/100 |
| table:0 | 5 | 88/90 | 5 | 80/90 |
| table:1 | 5 | 90/90 | 5 | 81/90 |
| table:2 | 5 | 86/90 | 5 | 72/90 |
| table:3 | 5 | 88/90 | 5 | 87/90 |
| table:4 | 5 | 89/90 | 5 | 72/90 |
| table:5 | 5 | 89/90 | 5 | 81/90 |

## Table cards (6 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract-wl | a-pilot-0_video_tesseract-wl | a-pilot-0_video-hlg-sdr_tesseract-wl minus a-pilot-0_video_tesseract-wl, points |
|---|---|---|---|
| exact match | 98.1% [97.0, 99.3] | 87.6% [83.0, 92.6] | +10.6 [+5.4, +15.0] |
| character accuracy | 99.7% [99.5, 99.9] | 92.2% [88.7, 95.9] | +7.4 [+3.8, +10.8] |
| complete record | 66.7% [46.7, 86.7] | 13.3% [3.3, 26.7] | +53.3 [+33.3, +73.3] |
| missing | 1.3% [0.2, 2.6] | 4.8% [2.2, 7.4] | -3.5 [-6.5, -0.9] |
| frames / fields | 30 / 540 | 30 / 540 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract-wl frames | a-pilot-0_video-hlg-sdr_tesseract-wl exact | a-pilot-0_video_tesseract-wl frames | a-pilot-0_video_tesseract-wl exact |
|---|---|---|---|---|
| table:0 | 5 | 88/90 | 5 | 80/90 |
| table:1 | 5 | 90/90 | 5 | 81/90 |
| table:2 | 5 | 86/90 | 5 | 72/90 |
| table:3 | 5 | 88/90 | 5 | 87/90 |
| table:4 | 5 | 89/90 | 5 | 72/90 |
| table:5 | 5 | 89/90 | 5 | 81/90 |

## Ladder cards (3 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract-wl | a-pilot-0_video_tesseract-wl | a-pilot-0_video-hlg-sdr_tesseract-wl minus a-pilot-0_video_tesseract-wl, points |
|---|---|---|---|
| exact match | 63.0% [59.0, 68.0] | 37.3% [26.0, 54.0] | +25.7 [+14.0, +36.0] |
| character accuracy | 73.1% [64.8, 84.6] | 45.7% [31.7, 66.0] | +27.4 [+18.6, +33.0] |
| complete record | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | +0.0 [+0.0, +0.0] |
| missing | 21.0% [7.0, 29.0] | 36.7% [13.0, 52.0] | -15.7 [-25.0, -6.0] |
| frames / fields | 15 / 300 | 15 / 300 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract-wl frames | a-pilot-0_video-hlg-sdr_tesseract-wl exact | a-pilot-0_video_tesseract-wl frames | a-pilot-0_video_tesseract-wl exact |
|---|---|---|---|---|
| ladder:0 | 5 | 68/100 | 5 | 54/100 |
| ladder:1 | 5 | 62/100 | 5 | 26/100 |
| ladder:2 | 5 | 59/100 | 5 | 32/100 |

Smallest reliable ladder size (exact >= 95% at that size and all larger): a-pilot-0_video-hlg-sdr_tesseract-wl 29, a-pilot-0_video_tesseract-wl None.

| size (em) | 8 | 10 | 12 | 14 | 17 | 20 | 24 | 29 | 35 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| a-pilot-0_video-hlg-sdr_tesseract-wl | 0/30 | 1/30 | 11/30 | 20/30 | 24/30 | 20/30 | 23/30 | 30/30 | 30/30 | 30/30 |
| a-pilot-0_video_tesseract-wl | 0/30 | 0/30 | 0/30 | 0/30 | 9/30 | 8/30 | 20/30 | 19/30 | 28/30 | 28/30 |

