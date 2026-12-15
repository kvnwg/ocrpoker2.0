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
establish generalization. Prioritize new capture conditions over more scale tuning.