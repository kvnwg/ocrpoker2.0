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
| Pilot-0 photos (25, upload copies) and video, video path (`video-eval`), HLG decode variant, text sharpness metric, contrast sweep | implemented; physical results preliminary (RESEARCH_LOG E013-E018) |

## Next
| Item | Depends on | Notes |
|---|---|---|
| **Pilot-0 finish on the Mac** | 25 HEIC originals in the block folders | `pilot-eval` (all engines incl. Apple Vision), then `video-eval --decode hlg-sdr` for the paired video vs photo comparison, then the contrast sweep on photos |
| Apple Vision first run | Pilot-0 photos on the Mac | adapter written but never executed |
| PaddleOCR baseline | Mac install | adapter written, not run |
| Engine and routing choice | physical train/val sessions | simulated ranking is a hypothesis only |
| Calibration method choice | physical train/val sessions | compare with `ocrbench calib-compare` |
| Track A sessions A-train-1, A-val-2, A-heldout-3 | Pilot-0 results | shot list adjusted from Pilot-0 |
| Track B Testing Hub sessions | written answers on screenshots and hand-history export; Pilot-0 distance result | provenance enforced by `validate-dataset` |

## Deferred until physical data justifies them (ADR-001 M3 to M7)
Marker-free localizer scored against ArUco (needed before Testing Hub frames can run the full pipeline), out-of-process engine workers and the Swift Apple Vision worker, fixture families as data files, guided session runner with EXIF time matching, Testing Hub layout profiles. SQLite store dropped.

## Gated
Custom model training only if measured physical results show existing engines plus preprocessing are insufficient on held-out sessions. Never trained on held-out data.

## Reporting rule
Every table states its source: simulated, physical-controlled-fixture, or physical-testing-hub. Fixture results are never reported as Testing Hub accuracy.
