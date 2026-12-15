# Physical pilot five-frame fusion

Development only, one controlled recording. Run from the repository root with src on
PYTHONPATH using the environment in PILOT_CROSS.md. Use the private output from
pilot_cross.py for the last argument. Supply a fresh private directory for fusion.

    python scripts/pilot_fusion.py ORIGINAL_MOV NEW_DIRECTORY CROSS_DIRECTORY/predictions.json

Five HLG-SDR frames per fixture are independently registered to the canonical grid
with ArUco. Fuse each BGR crop by pixel mean (rounded) or median before basic
preprocessing. Tesseract single-line OCR, fixture-v1 grammar, minimum confidence
0.5. Baseline requires 3/5 accepted identical readings. All 840 frame-field labels
and keys checked across arms. 336 new OCR crops. No additional subpixel registration.

| Method | Ladder correct / wrong / withheld | All correct / wrong / withheld |
|---|---|---|
| Vote | 40 / 1 / 19 | 146 / 2 / 20 |
| Mean | 36 / 6 / 18 | 141 / 6 / 21 |
| Median | 37 / 4 / 19 | 141 / 5 / 22 |
| Mean on abstentions | 41 / 5 / 14 | 147 / 6 / 15 |
| Median on abstentions | 42 / 3 / 15 | 148 / 4 / 16 |
| Both agree on abstentions | 41 / 3 / 16 | 147 / 4 / 17 |
| Both plus one accepted frame | 41 / 2 / 17 | 147 / 3 / 18 |

Three ladder fixtures and six table fixtures. Paired 95% fixture bootstrap intervals
for ladder correct-output coverage change vs voting were −15 to 0 points (mean) and
−10 to 0 (median). Corresponding accepted-error changes were 0 to +15 and 0 to +10.
2,000 resamples, seed 20261203. Very limited independent evidence. The final support
rule was exploratory after inspecting the fallback results. It still introduced an error.
Keep voting. This comparison cannot distinguish residual alignment from persistent
recognition errors. No production changes or external spend.

Checks passed for five-crop arithmetic with a single outlier, rejection of short groups,
baseline key uniqueness and rejection of mismatched ground truth.
## Residual translation check

Physical controlled pilot, same recording. Add `--refine` to the command above and
use a new private output directory. This addresses whether remaining misalignment
after the marker warp explains the earlier fusion deficit. For each field, register
the four surrounding crops to the middle exposure by translation-only ECC.
Require correlation at least 0.8 and displacement at most three canonical pixels.
Use cubic interpolation with replicated borders, retaining original crops on
nonconvergence or failed checks. Keep the baseline five-frame votes unchanged.

All 672 fits passed. Median displacement was 0.184 px, 95th percentile 0.513 px.
Verified identical source frame membership, field and truth for all 336 fused reads.

| Method | Ladder correct / wrong / withheld | All correct / wrong / withheld |
|---|---|---|
| Vote | 40 / 1 / 19 | 146 / 2 / 20 |
| Refined mean | 39 / 5 / 16 | 142 / 7 / 19 |
| Refined median | 37 / 3 / 20 | 139 / 5 / 24 |
| Both refined plus one accepted supporter on abstentions | 41 / 1 / 18 | 147 / 2 / 19 |

Mean fusion recovered three correct ladder reads versus unrefined mean, but
still had four more wrong than voting. The supported fallback added one correct
read. Its ladder correct coverage change interval was 0 to +5 percentage points
using the same bootstrap as above. Three ladder fixtures cannot establish safety
or a gain on unseen recordings. The effect includes extra interpolation. Keep voting.
Three synthetic tests passed for translation direction, blank crops and group size.
No changes to defaults or external spend.
