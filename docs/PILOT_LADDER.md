# Pilot ladder resampling

Physical-controlled-fixture development study, 2026-12-15. Same environment and input
as PILOT_CROSS.md. Run `python scripts/pilot_ladder.py PATH_TO_ORIGINAL NEW_PRIVATE_DIRECTORY`
with src on PYTHONPATH. Keep predictions outside Git. No external spend.

Hold HLG-SDR pixels, ArUco geometry, labels, Tesseract and policy fixed. Compare the
normal 64-pixel crop height with two alternate heights (before padding). Separately
replace warp then resize with direct projection to the 64-pixel crop grid. Direct
projection may sample slightly beyond crop edges. All variants use the same padding.
15 frames, three ladder fixtures, 300 observations and 60 five-frame decisions per arm.
All 300 baseline raw strings, decoded strings and confidences matched the previous HH
run by frame and field. Verified identical key sets for all five arms.

| Arm | Raw exact | Accepted correct | Accepted wrong | Withheld | Voted correct | Voted wrong |
|---|---:|---:|---:|---:|---:|---:|
| Standard 64 | 192 | 187 | 17 | 96 | 40 | 1 |
| Height 40 | 196 | 187 | 14 | 99 | 38 | 1 |
| Height 96 | 190 | 185 | 26 | 89 | 38 | 1 |
| Direct linear | 193 | 190 | 17 | 93 | 38 | 2 |
| Direct cubic | 197 | 194 | 30 | 76 | 41 | 3 |

Keep standard settings. Direct linear gained three correct outputs at equal total errors,
but its changes in errors by fixture were +2, −2, 0 and its voting results worsened.
Paired 95% fixture bootstrap intervals for direct linear minus standard were −1 to +4
percentage points for correct coverage and −2 to +2 for accepted errors (2,000 draws,
seed 20261203). Height 40 had the same correct count and three fewer errors, with
error change interval −4 to +2 points. Three clusters from one recording cannot
establish generalization. Prioritize new capture conditions over more scale tuning.## Channel isolation follow-up

Physical-controlled-fixture development only. Append `--channels` to the pilot_ladder.py
command above with a new private directory. Replaces scale variants with single BGR
planes after the same HLG-SDR warp, replicated to three channels before prep_basic.
All 300 baseline predictions including raw text and confidence matched the preceding
scale experiment exactly. Verified identical ordered frame IDs, fields and labels
across the four arms. No external spend.

| Input | Raw exact | Accepted correct | Accepted wrong | Withheld | Voted correct | Voted wrong |
|---|---:|---:|---:|---:|---:|---:|
| Standard grayscale | 192 | 187 | 17 | 96 | 40 | 1 |
| Blue | 167 | 165 | 18 | 117 | 35 | 1 |
| Green | 198 | 187 | 28 | 85 | 39 | 2 |
| Red | 167 | 162 | 14 | 124 | 32 | 1 |

Green gained six raw matches but zero usable correct outputs and 11 accepted errors
(+3.67 points, paired 95% fixture interval +2 to +5). Keep standard grayscale.
Exploratory post hoc check on the same rows required an accepted baseline read
and identical accepted text from at least one, two or three individual planes.
Correct/wrong counts were 183/9, 167/8 and 145/3 respectively. The first rule
removed eight errors at a cost of four correct outputs. Channels are correlated.
Check that tradeoff on a different recording before considering any change.

## Cross-family check of channel agreement

Run with `--channels --family table` and a new private output directory. Physical pilot,
six table fixtures, 30 frames, 540 fields, 2,160 OCR crops. This tests a different
fixture family from the same recording. It cannot establish recording independence.
The rule fixed before this run retains an accepted grayscale prediction only when
at least one separately accepted color channel gives identical decoded text.

| Input | Accepted correct | Accepted wrong | Withheld | Voted correct | Voted wrong |
|---|---:|---:|---:|---:|---:|
| Standard grayscale | 527 | 6 | 7 | 106 | 1 |
| Agreement | 525 | 5 | 10 | 106 | 1 |
| Blue | 512 | 13 | 15 | 104 | 2 |
| Green | 523 | 2 | 15 | 106 | 0 |
| Red | 508 | 14 | 18 | 102 | 3 |

Agreement lost two correct reads to prevent one accepted error. Paired 95% fixture
bootstrap intervals for changes in correct coverage and accepted errors respectively
were −0.74 to 0 and −0.56 to 0 percentage points. Voting counts stayed unchanged.
Green's lower error count here contrasts with its higher ladder error count.
Keep standard grayscale and voting. Four OCR passes have no demonstrated voting
advantage here. Prioritize another recording before tuning this rule further.

All 540 baseline rows matched the HH replay exactly. Recomputed ladder agreement
reproduced 183 correct and 9 wrong. Three local unit tests passed covering rejection,
shared errors and invalid pairings. No external spend or default changes.
