<!-- engine: applevision -->
# Paired comparison: video (applevision) vs photo (applevision)

- video (applevision): run `a-pilot-0_video-hlg-sdr_applevision`, condition `video`
- photo (applevision): run `a-pilot-0_applevision`, condition `dist-40_yaw-0_light-room_lock-on_mount-tripod`
- Mode: pipeline. Paired by fixture: only cards present in both arms count. 95% percentile bootstrap over fixture clusters (2000 resamples), the same resamples for both arms. Overlapping intervals or a difference interval that includes 0 means: not established.

## All cards (9 fixtures)

| metric | video (applevision) | photo (applevision) | video (applevision) minus photo (applevision), points |
|---|---|---|---|
| exact match | 4.2% [0.0, 12.8] | 88.7% [82.3, 94.8] | -84.5 [-94.2, -72.8] |
| character accuracy | 4.1% [0.0, 13.9] | 98.3% [97.0, 99.3] | -94.2 [-99.2, -83.7] |
| complete record | 0.0% [0.0, 0.0] | 33.3% [11.1, 66.7] | -33.3 [-66.7, -11.1] |
| missing | 95.7% [86.8, 100.0] | 7.7% [3.4, 12.7] | +88.0 [+77.1, +95.9] |
| frames / fields | 45 / 840 | 9 / 168 | |

| fixture | video (applevision) frames | video (applevision) exact | photo (applevision) frames | photo (applevision) exact |
|---|---|---|---|---|
| ladder:0 | 5 | 0/100 | 1 | 20/20 |
| ladder:1 | 5 | 0/100 | 1 | 20/20 |
| ladder:2 | 5 | 0/100 | 1 | 20/20 |
| table:0 | 5 | 35/90 | 1 | 15/18 |
| table:1 | 5 | 0/90 | 1 | 13/18 |
| table:2 | 5 | 0/90 | 1 | 14/18 |
| table:3 | 5 | 0/90 | 1 | 15/18 |
| table:4 | 5 | 0/90 | 1 | 16/18 |
| table:5 | 5 | 0/90 | 1 | 16/18 |

## Table cards (6 fixtures)

| metric | video (applevision) | photo (applevision) | video (applevision) minus photo (applevision), points |
|---|---|---|---|
| exact match | 6.5% [0.0, 19.4] | 82.4% [77.8, 87.0] | -75.9 [-86.1, -62.0] |
| character accuracy | 7.4% [0.0, 23.0] | 97.0% [96.1, 97.8] | -89.5 [-97.6, -73.9] |
| complete record | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] | +0.0 [+0.0, +0.0] |
| missing | 93.3% [80.0, 100.0] | 12.0% [8.3, 16.7] | +81.3 [+68.0, +90.7] |
| frames / fields | 30 / 540 | 6 / 108 | |

| fixture | video (applevision) frames | video (applevision) exact | photo (applevision) frames | photo (applevision) exact |
|---|---|---|---|---|
| table:0 | 5 | 35/90 | 1 | 15/18 |
| table:1 | 5 | 0/90 | 1 | 13/18 |
| table:2 | 5 | 0/90 | 1 | 14/18 |
| table:3 | 5 | 0/90 | 1 | 15/18 |
| table:4 | 5 | 0/90 | 1 | 16/18 |
| table:5 | 5 | 0/90 | 1 | 16/18 |

## Ladder cards (3 fixtures)

| metric | video (applevision) | photo (applevision) | video (applevision) minus photo (applevision), points |
|---|---|---|---|
| exact match | 0.0% [0.0, 0.0] | 100.0% [100.0, 100.0] | -100.0 [-100.0, -100.0] |
| character accuracy | 0.0% [0.0, 0.0] | 100.0% [100.0, 100.0] | -100.0 [-100.0, -100.0] |
| complete record | 0.0% [0.0, 0.0] | 100.0% [100.0, 100.0] | -100.0 [-100.0, -100.0] |
| missing | 100.0% [100.0, 100.0] | 0.0% [0.0, 0.0] | +100.0 [+100.0, +100.0] |
| frames / fields | 15 / 300 | 3 / 60 | |

| fixture | video (applevision) frames | video (applevision) exact | photo (applevision) frames | photo (applevision) exact |
|---|---|---|---|---|
| ladder:0 | 5 | 0/100 | 1 | 20/20 |
| ladder:1 | 5 | 0/100 | 1 | 20/20 |
| ladder:2 | 5 | 0/100 | 1 | 20/20 |

Smallest reliable ladder size (exact >= 95% at that size and all larger): video (applevision) None, photo (applevision) 8.

| size (em) | 8 | 10 | 12 | 14 | 17 | 20 | 24 | 29 | 35 | 42 |
|---|---|---|---|---|---|---|---|---|---|---|
| video (applevision) | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 | 0/30 |
| photo (applevision) | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |

