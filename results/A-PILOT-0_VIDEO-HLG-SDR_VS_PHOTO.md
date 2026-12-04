# A-pilot-0: video (hlg-sdr decode) vs photos at 40 cm straight-on, paired by card

Label: physical-controlled-fixture. Video: IMG_2334.MOV, 1080p HLG, 5 steady frames per card. Photos: full-resolution HEIC originals (block dist-40_yaw-0), run on the Mac 2026-12-04.

Apple Vision is NOT in this file. Its video run (`a-pilot-0_video-hlg-sdr_applevision`) is invalid: Vision stopped returning text partway through the run (96% empty fields, reference mode 8.9% exact, decay with run order). That is an engine failure, not a camera result. Fix in `engines.py` (RESEARCH_LOG E020); rerun on the Mac pending.

Generated with `ocrbench pair-compare <video run> <photo run> --cond-a video --cond-b dist-40_yaw-0_light-room_lock-on_mount-tripod`.

## Paired comparison: a-pilot-0_video-hlg-sdr_tesseract vs a-pilot-0_tesseract

- a-pilot-0_video-hlg-sdr_tesseract: run `a-pilot-0_video-hlg-sdr_tesseract`, condition `video`
- a-pilot-0_tesseract: run `a-pilot-0_tesseract`, condition `dist-40_yaw-0_light-room_lock-on_mount-tripod`
- Mode: pipeline. Paired by fixture: only cards present in both arms count. 95% percentile bootstrap over fixture clusters (2000 resamples), the same resamples for both arms. Overlapping intervals or a difference interval that includes 0 means: not established.

### All cards (9 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_tesseract | a-pilot-0_video-hlg-sdr_tesseract minus a-pilot-0_tesseract, points |
|---|---|---|---|
| exact match | 86.4% [75.2, 95.9] | 94.0% [90.2, 97.6] | -7.6 [-16.8, +1.3] |
| character accuracy | 88.7% [80.2, 97.4] | 97.6% [95.9, 99.4] | -8.9 [-15.8, -0.8] |
| complete record | 51.1% [24.4, 77.8] | 44.4% [11.1, 77.8] | +6.7 [-24.5, +42.2] |
| missing | 7.3% [1.0, 15.1] | 0.6% [0.0, 1.8] | +6.7 [+1.0, +13.5] |
| frames / fields | 45 / 840 | 9 / 168 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact | a-pilot-0_tesseract frames | a-pilot-0_tesseract exact |
|---|---|---|---|---|
| ladder:0 | 5 | 68/100 | 1 | 18/20 |
| ladder:1 | 5 | 65/100 | 1 | 19/20 |
| ladder:2 | 5 | 60/100 | 1 | 17/20 |
| table:0 | 5 | 86/90 | 1 | 18/18 |
| table:1 | 5 | 90/90 | 1 | 16/18 |
| table:2 | 5 | 89/90 | 1 | 18/18 |
| table:3 | 5 | 90/90 | 1 | 16/18 |
| table:4 | 5 | 89/90 | 1 | 18/18 |
| table:5 | 5 | 89/90 | 1 | 18/18 |

### Table cards (6 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_tesseract | a-pilot-0_video-hlg-sdr_tesseract minus a-pilot-0_tesseract, points |
|---|---|---|---|
| exact match | 98.7% [97.4, 99.6] | 96.3% [92.6, 100.0] | +2.4 [-2.2, +7.0] |
| character accuracy | 99.8% [99.5, 99.9] | 99.2% [98.2, 100.0] | +0.6 [-0.4, +1.7] |
| complete record | 76.7% [53.3, 93.3] | 66.7% [33.3, 100.0] | +10.0 [-40.0, +60.0] |
| missing | 0.2% [0.0, 0.6] | 0.0% [0.0, 0.0] | +0.2 [+0.0, +0.6] |
| frames / fields | 30 / 540 | 6 / 108 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact | a-pilot-0_tesseract frames | a-pilot-0_tesseract exact |
|---|---|---|---|---|
| table:0 | 5 | 86/90 | 1 | 18/18 |
| table:1 | 5 | 90/90 | 1 | 16/18 |
| table:2 | 5 | 89/90 | 1 | 18/18 |
| table:3 | 5 | 90/90 | 1 | 16/18 |
| table:4 | 5 | 89/90 | 1 | 18/18 |
| table:5 | 5 | 89/90 | 1 | 18/18 |

### Ladder cards (3 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract | a-pilot-0_tesseract | a-pilot-0_video-hlg-sdr_tesseract minus a-pilot-0_tesseract, points |
|---|---|---|---|
| exact match | 64.3% [60.0, 68.0] | 90.0% [85.0, 95.0] | -25.7 [-30.0, -22.0] |
| character accuracy | 74.9% [69.0, 84.4] | 95.6% [92.7, 98.8] | -20.8 [-26.4, -14.4] |
| complete record | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | +0.0 [+0.0, +0.0] |
| missing | 20.0% [8.0, 26.0] | 1.7% [0.0, 5.0] | +18.3 [+8.0, +26.0] |
| frames / fields | 15 / 300 | 3 / 60 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract frames | a-pilot-0_video-hlg-sdr_tesseract exact | a-pilot-0_tesseract frames | a-pilot-0_tesseract exact |
|---|---|---|---|---|
| ladder:0 | 5 | 68/100 | 1 | 18/20 |
| ladder:1 | 5 | 65/100 | 1 | 19/20 |
| ladder:2 | 5 | 60/100 | 1 | 17/20 |

Smallest reliable ladder size (exact >= 95% at that size and all larger): a-pilot-0_video-hlg-sdr_tesseract 29, a-pilot-0_tesseract 17.

| size (em) | 8 | 10 | 12 | 14 | 17 | 20 | 24 | 29 | 35 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| a-pilot-0_video-hlg-sdr_tesseract | 0/30 | 1/30 | 12/30 | 22/30 | 25/30 | 20/30 | 23/30 | 30/30 | 30/30 | 30/30 |
| a-pilot-0_tesseract | 3/6 | 4/6 | 6/6 | 5/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |


## Paired comparison: a-pilot-0_video-hlg-sdr_tesseract-wl vs a-pilot-0_tesseract-wl

- a-pilot-0_video-hlg-sdr_tesseract-wl: run `a-pilot-0_video-hlg-sdr_tesseract-wl`, condition `video`
- a-pilot-0_tesseract-wl: run `a-pilot-0_tesseract-wl`, condition `dist-40_yaw-0_light-room_lock-on_mount-tripod`
- Mode: pipeline. Paired by fixture: only cards present in both arms count. 95% percentile bootstrap over fixture clusters (2000 resamples), the same resamples for both arms. Overlapping intervals or a difference interval that includes 0 means: not established.

### All cards (9 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract-wl | a-pilot-0_tesseract-wl | a-pilot-0_video-hlg-sdr_tesseract-wl minus a-pilot-0_tesseract-wl, points |
|---|---|---|---|
| exact match | 85.6% [74.3, 95.1] | 93.5% [89.8, 97.0] | -7.9 [-18.4, +2.6] |
| character accuracy | 87.9% [78.6, 97.4] | 98.1% [97.1, 99.3] | -10.3 [-18.7, -0.6] |
| complete record | 44.4% [22.2, 68.9] | 33.3% [0.0, 66.7] | +11.1 [-22.2, +44.4] |
| missing | 8.3% [1.6, 16.4] | 1.8% [0.0, 3.6] | +6.5 [-0.2, +14.4] |
| frames / fields | 45 / 840 | 9 / 168 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract-wl frames | a-pilot-0_video-hlg-sdr_tesseract-wl exact | a-pilot-0_tesseract-wl frames | a-pilot-0_tesseract-wl exact |
|---|---|---|---|---|
| ladder:0 | 5 | 68/100 | 1 | 18/20 |
| ladder:1 | 5 | 62/100 | 1 | 19/20 |
| ladder:2 | 5 | 59/100 | 1 | 18/20 |
| table:0 | 5 | 88/90 | 1 | 17/18 |
| table:1 | 5 | 90/90 | 1 | 15/18 |
| table:2 | 5 | 86/90 | 1 | 18/18 |
| table:3 | 5 | 88/90 | 1 | 16/18 |
| table:4 | 5 | 89/90 | 1 | 18/18 |
| table:5 | 5 | 89/90 | 1 | 18/18 |

### Table cards (6 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract-wl | a-pilot-0_tesseract-wl | a-pilot-0_video-hlg-sdr_tesseract-wl minus a-pilot-0_tesseract-wl, points |
|---|---|---|---|
| exact match | 98.1% [97.0, 99.3] | 94.4% [88.9, 99.1] | +3.7 [-1.5, +9.8] |
| character accuracy | 99.7% [99.5, 99.9] | 98.9% [97.7, 99.8] | +0.8 [-0.3, +2.1] |
| complete record | 66.7% [46.7, 86.7] | 50.0% [16.7, 83.3] | +16.7 [-30.0, +66.7] |
| missing | 1.3% [0.2, 2.6] | 1.9% [0.0, 3.7] | -0.6 [-3.5, +2.2] |
| frames / fields | 30 / 540 | 6 / 108 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract-wl frames | a-pilot-0_video-hlg-sdr_tesseract-wl exact | a-pilot-0_tesseract-wl frames | a-pilot-0_tesseract-wl exact |
|---|---|---|---|---|
| table:0 | 5 | 88/90 | 1 | 17/18 |
| table:1 | 5 | 90/90 | 1 | 15/18 |
| table:2 | 5 | 86/90 | 1 | 18/18 |
| table:3 | 5 | 88/90 | 1 | 16/18 |
| table:4 | 5 | 89/90 | 1 | 18/18 |
| table:5 | 5 | 89/90 | 1 | 18/18 |

### Ladder cards (3 fixtures)

| metric | a-pilot-0_video-hlg-sdr_tesseract-wl | a-pilot-0_tesseract-wl | a-pilot-0_video-hlg-sdr_tesseract-wl minus a-pilot-0_tesseract-wl, points |
|---|---|---|---|
| exact match | 63.0% [59.0, 68.0] | 91.7% [90.0, 95.0] | -28.7 [-33.0, -22.0] |
| character accuracy | 73.1% [64.8, 84.6] | 97.2% [95.3, 98.8] | -24.1 [-30.6, -14.3] |
| complete record | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | +0.0 [+0.0, +0.0] |
| missing | 21.0% [7.0, 29.0] | 1.7% [0.0, 5.0] | +19.3 [+7.0, +27.0] |
| frames / fields | 15 / 300 | 3 / 60 | |

| fixture | a-pilot-0_video-hlg-sdr_tesseract-wl frames | a-pilot-0_video-hlg-sdr_tesseract-wl exact | a-pilot-0_tesseract-wl frames | a-pilot-0_tesseract-wl exact |
|---|---|---|---|---|
| ladder:0 | 5 | 68/100 | 1 | 18/20 |
| ladder:1 | 5 | 62/100 | 1 | 19/20 |
| ladder:2 | 5 | 59/100 | 1 | 18/20 |

Smallest reliable ladder size (exact >= 95% at that size and all larger): a-pilot-0_video-hlg-sdr_tesseract-wl 29, a-pilot-0_tesseract-wl 17.

| size (em) | 8 | 10 | 12 | 14 | 17 | 20 | 24 | 29 | 35 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| a-pilot-0_video-hlg-sdr_tesseract-wl | 0/30 | 1/30 | 11/30 | 20/30 | 24/30 | 20/30 | 23/30 | 30/30 | 30/30 | 30/30 |
| a-pilot-0_tesseract-wl | 3/6 | 5/6 | 6/6 | 5/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |


## Paired comparison: a-pilot-0_video-hlg-sdr_rapidocr-rec vs a-pilot-0_rapidocr-rec

- a-pilot-0_video-hlg-sdr_rapidocr-rec: run `a-pilot-0_video-hlg-sdr_rapidocr-rec`, condition `video`
- a-pilot-0_rapidocr-rec: run `a-pilot-0_rapidocr-rec`, condition `dist-40_yaw-0_light-room_lock-on_mount-tripod`
- Mode: pipeline. Paired by fixture: only cards present in both arms count. 95% percentile bootstrap over fixture clusters (2000 resamples), the same resamples for both arms. Overlapping intervals or a difference interval that includes 0 means: not established.

### All cards (9 fixtures)

| metric | a-pilot-0_video-hlg-sdr_rapidocr-rec | a-pilot-0_rapidocr-rec | a-pilot-0_video-hlg-sdr_rapidocr-rec minus a-pilot-0_rapidocr-rec, points |
|---|---|---|---|
| exact match | 78.6% [68.7, 88.1] | 76.8% [62.8, 88.0] | +1.8 [-4.5, +9.0] |
| character accuracy | 92.2% [88.2, 96.7] | 92.1% [83.4, 97.8] | +0.1 [-6.4, +7.8] |
| complete record | 8.9% [0.0, 26.7] | 0.0% [0.0, 0.0] | +8.9 [+0.0, +26.7] |
| missing | 5.2% [2.5, 8.6] | 4.8% [1.2, 8.9] | +0.5 [-3.6, +3.8] |
| frames / fields | 45 / 840 | 9 / 168 | |

| fixture | a-pilot-0_video-hlg-sdr_rapidocr-rec frames | a-pilot-0_video-hlg-sdr_rapidocr-rec exact | a-pilot-0_rapidocr-rec frames | a-pilot-0_rapidocr-rec exact |
|---|---|---|---|---|
| ladder:0 | 5 | 54/100 | 1 | 6/20 |
| ladder:1 | 5 | 61/100 | 1 | 14/20 |
| ladder:2 | 5 | 68/100 | 1 | 15/20 |
| table:0 | 5 | 80/90 | 1 | 17/18 |
| table:1 | 5 | 64/90 | 1 | 13/18 |
| table:2 | 5 | 82/90 | 1 | 17/18 |
| table:3 | 5 | 83/90 | 1 | 14/18 |
| table:4 | 5 | 79/90 | 1 | 16/18 |
| table:5 | 5 | 89/90 | 1 | 17/18 |

### Table cards (6 fixtures)

| metric | a-pilot-0_video-hlg-sdr_rapidocr-rec | a-pilot-0_rapidocr-rec | a-pilot-0_video-hlg-sdr_rapidocr-rec minus a-pilot-0_rapidocr-rec, points |
|---|---|---|---|
| exact match | 88.3% [80.9, 93.9] | 87.0% [79.6, 93.5] | +1.3 [-3.3, +7.2] |
| character accuracy | 97.8% [96.2, 99.0] | 97.8% [96.5, 98.9] | +0.1 [-0.8, +1.2] |
| complete record | 13.3% [0.0, 40.0] | 0.0% [0.0, 0.0] | +13.3 [+0.0, +40.0] |
| missing | 5.9% [1.7, 10.7] | 4.6% [0.9, 8.3] | +1.3 [-1.3, +3.7] |
| frames / fields | 30 / 540 | 6 / 108 | |

| fixture | a-pilot-0_video-hlg-sdr_rapidocr-rec frames | a-pilot-0_video-hlg-sdr_rapidocr-rec exact | a-pilot-0_rapidocr-rec frames | a-pilot-0_rapidocr-rec exact |
|---|---|---|---|---|
| table:0 | 5 | 80/90 | 1 | 17/18 |
| table:1 | 5 | 64/90 | 1 | 13/18 |
| table:2 | 5 | 82/90 | 1 | 17/18 |
| table:3 | 5 | 83/90 | 1 | 14/18 |
| table:4 | 5 | 79/90 | 1 | 16/18 |
| table:5 | 5 | 89/90 | 1 | 17/18 |

### Ladder cards (3 fixtures)

| metric | a-pilot-0_video-hlg-sdr_rapidocr-rec | a-pilot-0_rapidocr-rec | a-pilot-0_video-hlg-sdr_rapidocr-rec minus a-pilot-0_rapidocr-rec, points |
|---|---|---|---|
| exact match | 61.0% [54.0, 68.0] | 58.3% [30.0, 75.0] | +2.7 [-9.0, +24.0] |
| character accuracy | 85.1% [83.0, 86.6] | 85.1% [64.7, 95.7] | +0.0 [-11.7, +21.9] |
| complete record | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | +0.0 [+0.0, +0.0] |
| missing | 4.0% [2.0, 7.0] | 5.0% [0.0, 15.0] | -1.0 [-13.0, +7.0] |
| frames / fields | 15 / 300 | 3 / 60 | |

| fixture | a-pilot-0_video-hlg-sdr_rapidocr-rec frames | a-pilot-0_video-hlg-sdr_rapidocr-rec exact | a-pilot-0_rapidocr-rec frames | a-pilot-0_rapidocr-rec exact |
|---|---|---|---|---|
| ladder:0 | 5 | 54/100 | 1 | 6/20 |
| ladder:1 | 5 | 61/100 | 1 | 14/20 |
| ladder:2 | 5 | 68/100 | 1 | 15/20 |

Smallest reliable ladder size (exact >= 95% at that size and all larger): a-pilot-0_video-hlg-sdr_rapidocr-rec None, a-pilot-0_rapidocr-rec 42.

| size (em) | 8 | 10 | 12 | 14 | 17 | 20 | 24 | 29 | 35 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| a-pilot-0_video-hlg-sdr_rapidocr-rec | 0/30 | 5/30 | 11/30 | 19/30 | 19/30 | 24/30 | 24/30 | 25/30 | 30/30 | 26/30 |
| a-pilot-0_rapidocr-rec | 0/6 | 2/6 | 3/6 | 3/6 | 3/6 | 3/6 | 4/6 | 6/6 | 5/6 | 6/6 |


