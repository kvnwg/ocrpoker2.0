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

## Temporal sampling density

Run `python scripts/pilot_temporal.py ORIGINAL_MOV NEW_PRIVATE_DIRECTORY CROSS_DIRECTORY/predictions.json`
using the PILOT_CROSS environment. Physical development pilot only. Keep five frozen
frame indices per fixture and add the integer midpoint of each adjacent pair. Verified
all 36 new frames by marker family and decoded fixture ID before using labels.
672 fresh HLG-SDR Tesseract observations. Identical field sets and labels in each arm.
The midpoint-only sample is disjoint in time but shares all nine fixtures and one recording.

| Frames per fixture | Required matching accepted reads | Correct | Wrong | Abstain |
|---|---:|---:|---:|---:|
| Original five | 3 | 146 | 2 | 20 |
| Original first, middle, last | 2 | 144 | 1 | 23 |
| Four midpoints only | 3 | 141 | 1 | 26 |
| All nine | 6 | 145 | 1 | 22 |

Nine frames increased field OCR work by 80%. Net change was one fewer correct
ladder output and one fewer wrong table output. Both count differences had paired
fixture bootstrap intervals of −3 to 0 (95%, 2,000 draws, seed 20261203, counts
per nine sampled fixtures). Exploratory five-of-nine support gave the same totals.
For 16 of 168 fields none of the nine raw decoded strings matched truth, even
before confidence rejection. Voting cannot recover these by selecting an observed
string. Keep five frames. Target systematic recognition failures before increasing
sampling density. Three local midpoint checks passed for sorting, gaps and count.
No external spend or changes to production defaults.

## Independent recognizer on systematic ladder misses

Run `python scripts/pilot_rapid.py ORIGINAL_MOV NEW_PRIVATE_DIRECTORY CROSS_DIRECTORY/predictions.json TEMPORAL_DIRECTORY/midpoints.json`
in the pilot environment. Physical development only. RapidOCR 1.2.3 recognition-only,
same HLG-SDR warp and labels. Test both unfiltered and basic to separate preprocessing
from model effects. 480 new reads over the four interleaved frames per fixture.
Threshold 0.5, vote requires three of four. Confidence scales differ across engines.

| Input | Raw / 240 | Accepted correct / wrong | Voted correct / wrong / withheld | Persistent subset correct / wrong / withheld |
|---|---:|---|---|---|
| Tesseract basic | 153 | 150 / 14 | 37 / 1 / 22 | 0 / 1 / 15 |
| RapidOCR basic | 147 | 146 / 58 | 35 / 6 / 19 | 1 / 0 / 15 |
| RapidOCR unfiltered | 178 | 178 / 43 | 43 / 3 / 14 | 2 / 1 / 13 |

The subset comprises the 16 fields never read exactly by Tesseract over nine frames.
Selection uses truth, so this diagnoses complementarity only. No runtime routing.
Unfiltered RapidOCR gained two correct votes per ladder fixture over Tesseract.
Both additional wrong votes occurred on one fixture. The paired fixture bootstrap
95% interval for wrong-output change was 0 to +10 points (2,000 draws, seed 20261203).
With three fixtures from one recording the identical correct-count changes do not
establish precision. Combining these four frames with five historical RapidOCR sweep
frames gave 43 correct and 2 wrong for unfiltered versus 39 and 1 for Tesseract.
That exploratory combination mixes environments. Keep voting defaults unchanged.

Checked missing observations and altered truth raise pairing errors, verified all
540 distinct keys per nine-frame arm. No external spend. Test selective confidence
calibration on separate fixture content before considering a change.

## Confidence transfer on new ladder frames

Run `python scripts/pilot_quarter.py ORIGINAL_MOV NEW_PRIVATE_DIRECTORY` in the same
pilot environment. Training uses frozen unfiltered RapidOCR HLG-SDR predictions.
Hold out each ladder fixture and train on the other two (200 fields, 40 distinct
targets). Verify no target strings overlap the excluded fixture. Maximize accepted
correct subject to at most 1% accepted wrong on training fields, breaking ties
by fewer errors then higher threshold. This is an exploratory constraint, not the
0.1% project goal. Grid 0.5/0.6/0.7/0.8/0.9/0.95/0.99/1, abstain if infeasible.

All three folds selected 0.8 before inference. Each test frame lies halfway from
an original frame to the following midpoint, using integer floor. All 12 new
frames were disjoint from prior samples and passed identity checks. Same physical
recording and previously studied fixtures. This is development evidence only.

| Arm | Raw / 240 | Accepted correct | Wrong | Withheld | Voted correct / wrong / withheld |
|---|---:|---:|---:|---:|---|
| Tesseract basic 0.5 | 155 | 153 | 14 | 73 | 38 / 3 / 19 |
| RapidOCR unfiltered 0.5 | 174 | 174 | 51 | 15 | 42 / 3 / 15 |
| RapidOCR fold threshold | 174 | 103 | 3 | 134 | 26 / 1 / 33 |

Thresholding removed 48 errors at the cost of 71 correct reads. All three residual
errors came from fixture 0. Wrong rates per fixture were 3/80, 0/80, 0/80.
Overall accepted error 1.25%, coverage 44.17%. Only three clusters with overlapping
training folds, insufficient for a reliable generalization interval. Keep defaults.
480 fresh reads. Verified identical paired keys and truth, threshold boundary,
empty and leaking fold rejection, infeasible abstention and threshold reproduction.

Close this recording's exploratory pixel phase. More fitting on the same frames
risks overstating generalization. Next phase requires independent recording data
with fresh text content. Do not treat repeated desktop cards as unseen text.
No external spend. Keep raw files and predictions private.
