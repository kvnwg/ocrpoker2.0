# ROADMAP.md

The physical iPhone track is the core of the plan, not a later enhancement. Status tags: **implemented** (code and tests), **simulated-validated** (measured on synthetic frames only), **physically validated** (measured on real iPhone imagery). As of 2026-12-03 nothing is physically validated, and no earlier physical data is available: all physical evidence will come from our own sessions, starting with Pilot-0.

Order agreed on 2026-12-03 (ADR-001 amendments): M0, audit, M1, M2, Pilot-0, then measured physical losses decide what comes next.

## Done
| Item | Status |
|---|---|
| M0 freeze: v0 committed on `main`, branch `archive/v0-freeze`, golden checksums + test | done (tag `v0-freeze` local only: the proxy refuses tag pushes) |
| Audit of earlier work | done to the extent possible: repo access declined, own testing chosen; secondhand findings recorded (AUDIT.md, RESEARCH_LOG P1-P3) |
| M1 run format v1, pure metrics, cluster bootstrap CIs, paired differences | implemented; reproduces both v0 golden summaries exactly from stored predictions |
| M2 staged pipeline, oracle geometry, digital reference, error budget, shared grammar, per-kind routing, engine variants | implemented; reproduces v0 predictions exactly (RESEARCH_LOG E007) |
| Confidence-calibration comparison (7 methods, grouped cross-fitting) | implemented; simulated comparison only, no method selected |
| Small-text ladder fixture family | implemented; simulated-validated only |
| Pilot-0 protocol | written (docs/COLLECTION_PROTOCOL.md) |
| Pilot-0 photos (25, full resolution, all four engines incl. Apple Vision) and video, video path (`video-eval`), HLG decode variant, text sharpness metric, contrast sweep, paired video vs photo | implemented; physical results preliminary (RESEARCH_LOG E013-E020) |

## Status and handoff (2026-12-09, RESEARCH_LOG E028-E031)
Handoff rule: start with E030 and `datasets/provenance/AUTHORIZATION_RECORD.md` (CLAUDE.md "Mandatory context initialization"); the 2026-12-09 session is covered, the 2026-12-08 sessions are not.
Authorization: see RESEARCH_LOG E030 first (status, condition and the continuity protocol in CLAUDE.md). Current status: condition MET for session TH-dev-1 (2026-12-09) on 2026-12-10; offline retrospective work on it resumes. Other sessions are not covered.
- Scope: offline OCR research on prerecorded footage only (CLAUDE.md "Scope"). No decision engine, strategy, gameplay automation, client interaction, detection evasion or live processing.
- Rig: validated on fixtures (E025-E027: 4K, macro off, AE/AF LOCK; table amounts 105/105 on two runs).
- TH-dev-1 (`IMG_2539.MOV`): suspended in this repository (E030). Separately, a benchmark dependency is missing: no OBS screen recording and no sync screen exist for it, so no ground truth and no accuracy number can be produced for it. E029 is a first look without labels, not a measurement.
- Authorization record: owner-stated items and their verification status are in E030; nothing independently verified yet; `datasets/provenance/` is empty.
- The suspension was conditional (E030) and lifted for TH-dev-1 on 2026-12-10. Steps 1-6 below proceed for that session, retrospectively; a missing OBS recording limits ground truth to the hand-history export.
- Independent work that continues meanwhile, on fixture data only:
  - done: multi-frame voting with abstention (E032, `ocrbench vote`), silent errors about 4.5% to 1.4%;
  - done: card ranks by template matching (E033): 294/300 with 0 wrong reads vs tesseract 286/300 with about 8 wrong;
  - done: name roster snap, hint variant `+lex` (E034): table names 90/90 on all four dry runs, no wrong snaps;
  - pending held-out data: blur sigma 1.2 (E025-E027).

## Next (GGPoker-first, 2026-12-04, RESEARCH_LOG E021)
| Step | What | Why this and not something slower |
|---|---|---|
| 1. First Testing Hub capture (protocol `docs/TESTING_HUB_CAPTURE.md`; `sync-screen` and `align` implemented, E023) | iPhone on tripod (4K, HDR Video off, digit height >= distance / 140) films the Testing Hub while the computer screen-records the same session; ArUco calibration card shown full screen for 5 s at start and end; hand-history export | Shows the real failures instead of guessing from fixtures; one sitting |
| 2. Automatic labels | Calibration card gives a fixed screen-to-camera mapping (tripod does not move); time sync from screen changes; read each field on the clean screen recording (reference exact about 99%) and cross-check with the hand history; hand-check only where they disagree | No manual labelling of thousands of fields |
| 3. Baseline on real footage | Existing engines on camera frames vs the labels, split by field type | Tells us what is actually broken |
| 4. Fix the biggest failure first | Candidates, in rough order of cost: fixed region crops from a Testing Hub layout profile; card ranks by template matching instead of OCR; per-field engine routing; voting across video frames; consistency checks (amount format, names constant within a hand, pot arithmetic); abstain when unsure | Each is hours, not days |
| 5. Independent test | A separate Testing Hub recording, never used for tuning | The success measure |
| 6. Custom model | Only if 4 stalls; the automatic labels make training data cheap | Last resort |

Paused (low value per hour now): more fixture sessions (A-train/val/heldout), PaddleOCR baseline, calibration-method choice, contrast sweeps on photos, the separate ladder rig check (folded into step 1). Apple Vision video rerun: results already on Kevin's Mac, push when convenient.

## Deferred until physical data justifies them (ADR-001 M3 to M7)
Marker-free localizer (replaced for now by the per-session calibration card on a fixed tripod), out-of-process engine workers and the Swift Apple Vision worker, fixture families as data files, guided session runner with EXIF time matching. Testing Hub layout profiles move to Next, step 4. SQLite store dropped.

## Gated
Custom model training only if measured physical results show existing engines plus preprocessing are insufficient on held-out sessions. Never trained on held-out data.

## Reporting rule
Every table states its source: simulated, physical-controlled-fixture, or physical-testing-hub. Fixture results are never reported as Testing Hub accuracy.
