# Paired comparison: a-pilot-0_video-hlg-sdr_rapidocr-rec vs a-pilot-0_video_rapidocr-rec

- a-pilot-0_video-hlg-sdr_rapidocr-rec: run `a-pilot-0_video-hlg-sdr_rapidocr-rec`
- a-pilot-0_video_rapidocr-rec: run `a-pilot-0_video_rapidocr-rec`
- Mode: pipeline. Paired by fixture: only cards present in both arms count. 95% percentile bootstrap over fixture clusters (2000 resamples), the same resamples for both arms. Overlapping intervals or a difference interval that includes 0 means: not established.

## All cards (9 fixtures)

| metric | a-pilot-0_video-hlg-sdr_rapidocr-rec | a-pilot-0_video_rapidocr-rec | a-pilot-0_video-hlg-sdr_rapidocr-rec minus a-pilot-0_video_rapidocr-rec, points |
|---|---|---|---|
| exact match | 78.6% [68.7, 88.1] | 62.1% [47.7, 76.4] | +16.4 [+9.6, +24.2] |
| character accuracy | 92.2% [88.2, 96.7] | 80.6% [70.2, 91.8] | +11.6 [+4.6, +17.9] |
| complete record | 8.9% [0.0, 26.7] | 0.0% [0.0, 0.0] | +8.9 [+0.0, +26.7] |
| missing | 5.2% [2.5, 8.6] | 11.8% [7.0, 16.6] | -6.5 [-11.5, -1.7] |
| frames / fields | 45 / 840 | 45 / 840 | |

| fixture | a-pilot-0_video-hlg-sdr_rapidocr-rec frames | a-pilot-0_video-hlg-sdr_rapidocr-rec exact | a-pilot-0_video_rapidocr-rec frames | a-pilot-0_video_rapidocr-rec exact |
|---|---|---|---|---|
| ladder:0 | 5 | 54/100 | 5 | 43/100 |
| ladder:1 | 5 | 61/100 | 5 | 27/100 |
| ladder:2 | 5 | 68/100 | 5 | 31/100 |
| table:0 | 5 | 80/90 | 5 | 69/90 |
| table:1 | 5 | 64/90 | 5 | 61/90 |
| table:2 | 5 | 82/90 | 5 | 70/90 |
| table:3 | 5 | 83/90 | 5 | 75/90 |
| table:4 | 5 | 79/90 | 5 | 63/90 |
| table:5 | 5 | 89/90 | 5 | 83/90 |

## Table cards (6 fixtures)

| metric | a-pilot-0_video-hlg-sdr_rapidocr-rec | a-pilot-0_video_rapidocr-rec | a-pilot-0_video-hlg-sdr_rapidocr-rec minus a-pilot-0_video_rapidocr-rec, points |
|---|---|---|---|
| exact match | 88.3% [80.9, 93.9] | 78.0% [71.9, 84.3] | +10.4 [+6.7, +14.3] |
| character accuracy | 97.8% [96.2, 99.0] | 95.5% [94.2, 97.0] | +2.3 [+1.4, +3.3] |
| complete record | 13.3% [0.0, 40.0] | 0.0% [0.0, 0.0] | +13.3 [+0.0, +40.0] |
| missing | 5.9% [1.7, 10.7] | 7.2% [3.3, 11.9] | -1.3 [-3.1, +0.6] |
| frames / fields | 30 / 540 | 30 / 540 | |

| fixture | a-pilot-0_video-hlg-sdr_rapidocr-rec frames | a-pilot-0_video-hlg-sdr_rapidocr-rec exact | a-pilot-0_video_rapidocr-rec frames | a-pilot-0_video_rapidocr-rec exact |
|---|---|---|---|---|
| table:0 | 5 | 80/90 | 5 | 69/90 |
| table:1 | 5 | 64/90 | 5 | 61/90 |
| table:2 | 5 | 82/90 | 5 | 70/90 |
| table:3 | 5 | 83/90 | 5 | 75/90 |
| table:4 | 5 | 79/90 | 5 | 63/90 |
| table:5 | 5 | 89/90 | 5 | 83/90 |

## Ladder cards (3 fixtures)

| metric | a-pilot-0_video-hlg-sdr_rapidocr-rec | a-pilot-0_video_rapidocr-rec | a-pilot-0_video-hlg-sdr_rapidocr-rec minus a-pilot-0_video_rapidocr-rec, points |
|---|---|---|---|
| exact match | 61.0% [54.0, 68.0] | 33.7% [27.0, 43.0] | +27.3 [+11.0, +37.0] |
| character accuracy | 85.1% [83.0, 86.6] | 62.0% [56.5, 66.3] | +23.1 [+20.2, +26.5] |
| complete record | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | +0.0 [+0.0, +0.0] |
| missing | 4.0% [2.0, 7.0] | 20.0% [19.0, 22.0] | -16.0 [-20.0, -12.0] |
| frames / fields | 15 / 300 | 15 / 300 | |

| fixture | a-pilot-0_video-hlg-sdr_rapidocr-rec frames | a-pilot-0_video-hlg-sdr_rapidocr-rec exact | a-pilot-0_video_rapidocr-rec frames | a-pilot-0_video_rapidocr-rec exact |
|---|---|---|---|---|
| ladder:0 | 5 | 54/100 | 5 | 43/100 |
| ladder:1 | 5 | 61/100 | 5 | 27/100 |
| ladder:2 | 5 | 68/100 | 5 | 31/100 |

Smallest reliable ladder size (exact >= 95% at that size and all larger): a-pilot-0_video-hlg-sdr_rapidocr-rec None, a-pilot-0_video_rapidocr-rec None.

| size (em) | 8 | 10 | 12 | 14 | 17 | 20 | 24 | 29 | 35 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| a-pilot-0_video-hlg-sdr_rapidocr-rec | 0/30 | 5/30 | 11/30 | 19/30 | 19/30 | 24/30 | 24/30 | 25/30 | 30/30 | 26/30 |
| a-pilot-0_video_rapidocr-rec | 0/30 | 0/30 | 0/30 | 1/30 | 5/30 | 10/30 | 15/30 | 22/30 | 23/30 | 25/30 |

