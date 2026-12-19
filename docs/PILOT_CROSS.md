# A-pilot-0 physical pixel replay

Physical-controlled-fixture, development only. One 1080p recording, nine fixtures,
five frames each. From the repository root with src on PYTHONPATH, run
`python scripts/pilot_cross.py PATH_TO_ORIGINAL NEW_PRIVATE_DIRECTORY`.
Keep outputs outside Git. Set FFMPEG and TESSERACT_CMD to executable paths if needed.
Tested with FFmpeg 4.4.4, OpenCV 5.1.0 and Tesseract 5.4.0 on Windows.
The script checks the original hash and IDs against the frozen pilot cohort.
All 45 frames passed in every arm, with 840 unique frame-field keys per arm.

O denotes OpenCV and H denotes FFmpeg 16-bit plus the repository HLG-to-SDR conversion.
The first letter selects pixels and the second selects ArUco geometry. Each paired
comparison uses the same stored frame indices, labels, grammar, basic preprocessing,
PSM 7 and 0.5 threshold. TIFF batches use one page per crop with mean integer word
confidence. Counts differ from the historical environment (H/H raw 724 vs 726,
accepted wrong 23 vs 29). Comparisons below are within this fresh run only.

| Arm | Raw correct | Accepted correct | Accepted wrong | Rejected |
|---|---:|---:|---:|---:|
| OO | 604 | 584 | 40 | 216 |
| OH | 599 | 587 | 46 | 207 |
| HO | 717 | 706 | 24 | 110 |
| HH | 724 | 714 | 23 | 103 |
| HH plus unsharp mask | 738 | 715 | 27 | 98 |

Holding O geometry fixed, H pixels gained 13.45 raw percentage points
(95% paired fixture bootstrap 7.93 to 20.36). Holding H geometry fixed the gain
was 14.88 points (10.49 to 19.89). Changing geometry alone gained 0.83 points
on H pixels and lost 0.60 on O pixels. Decoder choice dominates this contrast.
This does not separate tone mapping from other decoder differences or rule out
alignment errors shared by both localizers. Intervals use 2,000 draws, seed 20261203.

Same post-resize sharpening as the simulated study. Raw gains 27, losses 13.
Accepted correct changed by +0.12 points (−1.81 to +2.18), accepted wrong by
+0.48 (−0.86 to +1.88). On the ladder, accepted correct rose 187 to 193 but
accepted wrong rose 17 to 23. Five-frame voting changed correct/wrong/abstain
from 146/2/20 to 143/1/24 across 168 groups. Keep sharpening disabled.
No held-out validation, no external spend and no change to defaults.
