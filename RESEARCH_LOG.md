# RESEARCH_LOG.md (experiment ledger)

Each entry: hypothesis, configuration, result, decision. Source labels: `simulated`, `physical-controlled-fixture`, `physical-testing-hub`, `secondhand` (reported elsewhere, not reproduced here).

## P1-P3: transferred prior findings (secondhand, 2026-12-03)
Source: findings summary supplied by Kevin (PokerScribe physical report; OCRpoker BENCHMARKS and RESEARCH_LOG). Not rerun, code not seen.
- P1 (physical, Apple Vision, generic tokens): 63.6-72.1% correct, 12.4-14.8% incorrect, 13.2-24.1% missing across three uncontrolled runs. Small text worst. Confidence barely separated correct (0.95-0.96) from incorrect (0.89-0.90). Unidentified frames excluded from accuracy.
- P2 (synthetic, 8 interface families): clean Tesseract 83.4% vs RapidOCR 67.9%; degraded with ground-truth geometry 21.4% vs 17.6%; with detected geometry 3.7% vs 5.3%. Localization was a large additional loss on top of degradation.
- P3: RapidOCR dropped the pound sign in 58/187 clean fields; missing reads were the most frequent failure in 9/10 degraded runs; no preprocessing proven.
- Decision: v2 must measure localization separately (ADR-001), score confidence calibration per engine, include small text, and treat currency/abbreviated number formats in the shared grammar.

## E001: harness v0 smoke (simulated, 2026-12-03)
- Hypothesis: fiducial calibration plus fixed crops give a working end-to-end harness.
- Config: fixtures 0-5, clean and tilt30, Tesseract and RapidOCR (full pipeline), preproc basic.
- Result: works end to end. Two harness defects found: (a) Tesseract runs as a subprocess, so its CPU and memory were missing from resource numbers; fixed by sampling the process tree and counting child CPU. (b) RapidOCR's full detect+recognize pipeline fragments single-line crops (for example `508,067` read as `508`, `8`, `061`, `>`, `1`) at about 1 s per crop; recognition-only mode reads them correctly at about 15 ms.
- Decision: benchmark RapidOCR in both modes as separate engines (`rapidocr`, `rapidocr-rec`); disable engine-internal score filtering so one shared rejection policy applies.

## E002: simulated dev baselines (simulated, 2026-12-03)
- Hypothesis: engine ranking under controlled artefacts, as a harness check and a golden reference for refactoring. Not a physical or Testing Hub claim.
- Config: dev fixtures 0-11, 22 conditions (clean, tilt, glare, moire, blur, exposure, JPEG, small scale), preproc basic, Linux 2 vCPU. Runs: `results/runs/dev_tesseract_basic`, `results/runs/dev_rapidocrrec_basic`.
- Result (overall, no CIs yet): Tesseract exact 85.3%, record 29.2%, 73 ms per crop; RapidOCR-rec exact 85.6%, record 11.7%, 12 ms per crop. Complementary by kind (amounts 86.1% vs 96.1%; ranks 84.7% vs 75.8%). Calibration failed 0% in every condition. Clean-frame record accuracy only 50% (Tesseract) and 8% (RapidOCR-rec) despite 97%/87% field accuracy. Confidence AUROC 0.94 (Tesseract) vs 0.56 (RapidOCR-rec).
- Decision: keep as goldens. Do not choose an engine from this. Cancelled the remaining simulated preprocessing ablations: preprocessing must be decided on physical held-out data, and simulated sweeps duplicate OCRpoker's richer generator.

## E003: architecture review (2026-12-03)
- Trigger: Kevin asked for a critical review and a better architectural approach.
- Finding: v0 hides localization (fiducials), has separate Track A/B code paths, no error attribution, unfair engine comparison, no uncertainty, run-time metrics, in-process engines, no small-text probe.
- Decision: ADR-001 proposed (paired-sample data model, staged pipeline with oracle injection and digital-reference ceiling, fiducials as ground truth for marker-free localizers, engine workers with per-kind routing, SQLite predictions store with bootstrap CIs, fixture families plus text ladder, guided sessions with EXIF time matching, Testing Hub layout profiles). Status: awaiting go-ahead. Physical collection (A-train-1) on hold until the v2 fixtures exist.
