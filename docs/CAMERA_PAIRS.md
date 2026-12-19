# Paired camera OCR audit

Physical-controlled-fixture, development only. Frozen inputs at 0e2b083. From the repo root
with ocrbench installed run `python scripts/camera_pairs.py`. No new inference or paid compute.
Columns after each comparison label are N, raw exact count, raw gains, raw regressions,
accepted correct, accepted wrong, rejected, then paired 95% interval for change in accepted
correct / N (percentage points, 2,000 fixture resamples, seed 20261203). Fixed 0.5 threshold.
Filter comparisons use basic for that decoder and engine. Frame and field keys, truth and
fixture identity must agree. Frame IDs identify extraction positions, not verified pixel identity.

## A-pilot-0 video

45 frames, nine fixtures, five frames each, one recording. The 840 reads are correlated.
With basic Tesseract, changing OpenCV to HLG-SDR fixed 138 and broke 16 raw reads.
Accepted correct rose from 591 to 718 (+15.12 points, interval +9.75 to +21.51).
Accepted wrong fell from 39 to 29. RapidOCR basic also gained 132 accepted correct.
All frames localized. Median edge contrast rose from 117 to 165, median marker RMS
fell from 3.15 to 1.04 px and median image MAE vs reference fell from 101.6 to 38.8.
The decode path changes downstream localization too. This comparison cannot apportion
gains between tone mapping and alignment. No oracle geometry or source pixels here.

Of 114 HLG-SDR Tesseract misses, 113 were correct in the digital reference.
107 misses were on the size ladder. Sizes 8, 10 and 12 missed 30, 29 and 18 of 30
each. Sizes 29, 35 and 42 missed none. Size is confounded with content and position.
Next capture should vary size while holding text fixed and include manually checked corners.

## Independent changes at fixed HLG-SDR

| Arm | Raw exact | Accepted correct | Accepted wrong | Rejected |
|---|---:|---:|---:|---:|
| Tesseract basic | 726 | 718 | 29 | 93 |
| Tesseract stretch | 731 | 719 | 24 | 97 |
| RapidOCR basic | 660 | 575 | 101 | 164 |
| RapidOCR no filter | 732 | 631 | 65 | 144 |
| Tesseract basic then RapidOCR basic on rejects | 732 | 732 | 62 | 46 |
| Same, require identical text | 726 | 722 | 29 | 89 |

Stretch gained one correct output (interval −0.60 to +0.74 points). Removing filtering
for RapidOCR gained 56 (+1.60 to +12.18 points). Confidence scales differ by engine.
Agreement only rescues rejected valid-confidence text. It can repeat a shared error.
With basic preprocessing it added 4 correct pilot outputs and 3, 2, 1 on desk-dry-0,
1, 2 respectively, with zero observed added errors. Desk 3 lacks paired RapidOCR.
The three desktop sessions repeat four fixtures. All are development data.
The unfiltered secondary engine added 7 correct and zero wrong on pilot with agreement,
versus 38 correct and 30 wrong without agreement. No unfiltered desktop comparison.

Separately, rescuing five-frame abstentions with three matching raw reads and at least
two accepted supporters added one correct pilot output. Across four desktop Tesseract
runs it added four correct and two wrong. Reject this relaxation. Keep defaults unchanged.

## Photo controls

Pair by fixture and field within each series (three tables and one ladder, 74 fields).
Distance series at zero yaw used ladder 0. At 40/70/110 cm, accepted correct was
70/70/66. Yaw series at 40 cm used ladder 1. At 0/30/45 degrees, accepted correct
was 69/61/65 with 1/5/5 accepted errors. All change intervals include zero. One photo
per fixture per condition cannot isolate focus, glare or perspective. No held-out claim.
