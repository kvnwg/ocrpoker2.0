# E038 measurement replay

Physical-controlled-fixture, development only. Stored predictions at ae00cef, no new inference.
Run python -m pytest -q tests/test_fixture_replay.py to check the combined arm.
Four desk-dry sessions repeat the same four fixture IDs (three tables and one ladder),
five frames per fixture. The 1,480 field observations are correlated. The combined
arm uses a roster hint and cannot establish unassisted generalization.

| Run | Base raw | Combined raw (95% fixture bootstrap) | Accepted wrong / 370 | Confident wrong / 370 | Voted correct / wrong / withheld |
|---|---|---|---|---|---|
| 0 | 80.5% | 85.4% (70.0–97.2) | 15 | 3 | 60 / 1 / 13 |
| 1 | 77.0% | 82.2% (57.9–96.1) | 16 | 3 | 58 / 2 / 14 |
| 2 | 82.2% | 88.1% (66.2–100) | 11 | 0 | 62 / 0 / 12 |
| 3 | 84.3% | 88.9% (69.2–100) | 9 | 0 | 62 / 0 / 12 |

Default bootstrap (2,000 draws, seed 20261203). Intervals are exploratory with four clusters.
E038 single-frame silent errors match all accepted errors. The legacy high-confidence
counter misses 45 of 51. Of 1,275 raw matches, 68 were rejected, leaving 1,207
correct outputs. Of 205 raw misses, 199 matched on digital reference by frame and field.
This gap includes capture, localization and preprocessing effects. No oracle geometry
arm in these runs isolates them. The 56 voted losses comprised 28 name, 24 amount
and 4 rank fields. Prioritize paired crop and digital-reference review on new fixtures.

Exploratory combined-arm sweep with vote share fixed at 0.6, changing only reject_thr.
At 0.5, 0.4, 0.3, 0.2 and 0.0, correct/wrong counts out of 296 were respectively
242/3, 246/4, 250/6, 252/8 and 254/13. Keep 0.5. Hold out new fixture content
and recording sessions before any promotion. No external spend (CAD 0).

Storage guard covers v1 write_run including partial and legacy collisions. Explicit
force paths can remove directories before write_run. Avoid force and use fresh paths.
CI currently runs on pushes to the audit branch and manual dispatch only.
