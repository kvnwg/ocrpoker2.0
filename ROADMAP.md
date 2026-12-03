# ROADMAP.md

The physical iPhone track is the core of the plan, not a later enhancement. Status tags: **implemented** (code exists and tested), **simulated-validated** (measured on synthetic frames only), **physically validated** (measured on real iPhone imagery). As of 2026-12-03 nothing is physically validated.

## Phase 1: Research infrastructure
| Item | Status |
|---|---|
| Modular repo, regression tests, CLI | implemented (see ARCHITECTURE.md) |
| Reproducible benchmark (seeds, config hash, env info, per-field logs) | implemented |
| Fixtures with ground truth, dev/heldout split with disjoint text pools | implemented |
| Dataset ingest, provenance checks, per-session immutable splits, leakage detection | implemented |
| Annotation schema and validator (Testing Hub frames) | implemented; no annotation GUI yet |
| Experiment ledger | RESEARCH_LOG.md |
| Architecture v2 | proposed in docs/adr/ADR-001-architecture-v2.md, awaiting go-ahead |
| Audit of earlier PokerScribe code | **blocked**: repo not provided (AUDIT.md) |

## Phase 2: OCR baselines
| Engine | Status |
|---|---|
| Tesseract, RapidOCR (full, rec-only) | simulated-validated (BENCHMARKS.md) |
| PaddleOCR | adapter written, not run (heavy install, planned on Mac) |
| Apple Vision | adapter written, untested (macOS only) |
| Lightweight ONNX recognisers beyond RapidOCR | not started |
Run all engines on the same physical sessions before choosing; simulated ranking is a hypothesis only.

## Phase 3: Physical iPhone camera research (primary)
Measure on real photos: perspective, lens distortion (marker residual), autofocus (edge rise, hunting), motion blur, glare, moire, exposure/white balance (EXIF plus ramp), compression, small text, distance, angle, ambient light.
Instruments implemented: calibration geometry metrics, slanted-edge rise, ramp separation, moire RMS, glare fraction, hunting statistics. All unvalidated on real images until the first session is ingested.
Preprocessing ablations (none/basic/otsu/clahe) are run per factor on dev, confirmed on held-out.

## Phase 4: Physical dataset collection (see docs/COLLECTION_PROTOCOL.md)
- Track A, controlled fixtures: 3 sessions (train/val/heldout), 75 photos + 4 videos each.
- Track B, GGPoker Testing Hub (authorized, offline): 3 sessions, 25 paired states + 20 matrix photos + 2 videos each, with paired digital screenshots as secondary reference.
- Start with `A-train-1` only; adjust protocol from its failures before the rest.

## Phase 5: Training and optimization (gated)
Only if Phase 2/3 show engines plus preprocessing are insufficient on held-out physical data. Candidates: fine-tuning a pretrained recogniser, camera-specific augmentation, confidence calibration, hard-example mining, quantization. Each is compared to the established baseline on unseen sessions. Held-out sessions are never trained on.

## Phase 6: Reliability
Unseen sessions, lighting, display resolutions, camera positions, fonts and rendering styles, degraded images, long offline runs. Testing Hub evaluation stays offline and within RA-2026-001. No connection to public gameplay or live recommendations.

## Reporting rule
Every table states its source: simulated, physical-controlled-fixture, or physical-testing-hub. Fixture results are never reported as Testing Hub accuracy.
