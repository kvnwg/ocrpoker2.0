# Simulated pixel experiment

Run python scripts/simulated_pixels.py with src on PYTHONPATH and Tesseract 5 on PATH.
OpenCV 5.1.0 and Tesseract 5.4.0, English PSM 7. No camera files. Two batches of
48 seeded six-character strings in one synthetic font. Seven paired variants each,
672 OCR calls at the page level. Concatenate tokens and require minimum word
confidence 50 for acceptance. This diagnostic has its own output policy.

| Input | Raw exact / 96 | Accepted correct | Accepted wrong | Rejected |
|---|---:|---:|---:|---:|
| 32 px crop | 78 | 76 | 8 | 12 |
| 20 px crop | 65 | 62 | 19 | 15 |
| 20 px sharpened | 70 | 66 | 17 | 13 |
| 20 px shifted down 5 px | 72 | 70 | 18 | 8 |
| 20 px blurred | 19 | 18 | 23 | 55 |
| Blur plus stretch | 19 | 18 | 20 | 58 |
| Blur plus sharpening | 54 | 48 | 24 | 24 |

Gaussian blur sigma 0.85 before basic preprocessing. Unsharp masking after resizing
uses twice the input minus its sigma 3 Gaussian smoothing. On blurred inputs this
recovered 20 and 15 raw matches with no raw regressions. Accepted errors moved
11 to 8 then 12 to 16. On sharp small text the second batch lost three raw matches
while gaining five. A vertical shift changed positioning and clipping together.
Do not promote sharpening. Validate with real matched crops, confidence calibration
and independent recordings. No external spend and no changes to recognition defaults.
