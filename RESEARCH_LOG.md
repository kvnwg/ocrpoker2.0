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

## E004: M0 freeze (2026-12-03)
- v0 committed as the first commit on `main` (d8cd0f9) with golden checksums (`results/runs/GOLDENS.sha256`) and a test that fails if any golden byte changes.
- Tag `v0-freeze` created locally; pushing it returned HTTP 403 from the session's git proxy (branch pushes work). Not retried. Published the same commit as branch `archive/v0-freeze` instead. Kevin can push the tag from his machine if he wants one.

## E005: audit outcome (2026-12-03)
- Read-only access to OCRpoker was declined; earlier physical images (PokerScribe) are not available. Kevin: "we'll have to do our own testing."
- Decision: no reuse, no import. Secondhand findings (P1-P3) stay as priors. Pilot-0 moves to the front of the physical work.

## E006: M1 run format and metrics (2026-12-03)
- Hypothesis: every reported number can be a pure function of stored per-field predictions.
- Decision: JSONL run format v1 (manifest, frames, predictions with raw engine text) instead of the SQLite store proposed in ADR-001; v0 already stored raw predictions, and the scale (thousands of rows per run) does not need a database.
- Result: from the stored v0 files alone, `metrics.py` reproduces both golden `summary.json` files exactly: overall and all 22 conditions, every count, rate, percentile and per-kind value (floating means within 1e-12), and every per-field flag (exact, edit distance, missing, rejected, confident-wrong) on all 9,504 rows.
- New: 95% cluster bootstrap (12 fixture clusters). Tesseract (whitelists) exact match 85.3% [83.9, 86.7]; RapidOCR-rec 85.6% [82.2, 88.7]; complete record 29.2% [17.8, 40.5] vs 11.7% [3.0, 24.4]. Simulated; the overall exact-match difference is not established.

## E007: M2 staged pipeline (2026-12-03)
- Hypothesis: the staged v1 pipeline with the v0 configuration reproduces v0 predictions exactly, and oracle modes attribute losses.
- Changes: Tesseract split into `tesseract` (no hints, the fair baseline) and `tesseract+wl` (v0 whitelists). The legacy runner maps `tesseract` to `tesseract+wl` so v0 behaviour is unchanged.
- Result (subset test, 2 fixtures x 5 hard conditions): 0 differences in decoded text, confidence or stage for both engines (180 fields each). Full-scale result in E009.
- Table fixture rendering and simulated degradations pinned by hash before the family refactor and verified byte-identical after it.

## E008: confidence-calibration comparison on the v0 goldens (simulated, 2026-12-03)
- Setup: 7 methods (raw, 10-bin histogram, Platt, isotonic, Platt per kind, isotonic per kind, logistic on confidence + grammar validity + kind), 4 grouped folds by fixture, out-of-fold predictions, threshold for a 99% accepted-accuracy target chosen on training folds.
- Tesseract (+wl): raw confidence already ranks well (AUROC 0.94). Isotonic per kind lowers Brier by 13.9 x1e-3 [7.8, 20.1] at the same coverage (85.4% vs 85.0% at about 99% accepted accuracy).
- RapidOCR-rec: raw confidence barely ranks (AUROC 0.56); global maps fix the scale (ECE 0.21 to under 0.02) but cannot rescue ranking (coverage at the 99% target about 0%). Per-kind and feature methods recover ranking (AUROC 0.85 to 0.89) and accept 60-66% of reads at about 98.5% accuracy.
- Interpretation: the useful signal for RapidOCR is field kind and grammar validity, not its confidence. Hypothesis for physical data; no method selected.

## E009: full-scale v1 simulated runs (2026-12-03)
- Runs (inference only, `scripts/run_v1_benchmarks.sh`): `v1_sim_dev_tesseract-wl`, `v1_sim_dev_tesseract`, `v1_sim_dev_rapidocr-rec` (12 dev table cards x 22 conditions x 3 modes) and two ladder runs (6 cards x 10 conditions). Reports rebuilt from stored predictions (`scripts/make_reports.sh`).
- M2 acceptance at full scale: pipeline predictions equal the v0 goldens on all 4,752 rows for both `tesseract+wl` and `rapidocr-rec` (0 differences; `scripts/check_v1_equivalence.py`).
- Error budget (simulated): digital-reference ceiling 98.1% (`tesseract`), 97.7% (`tesseract+wl`), 89.4% (`rapidocr-rec`); camera loss 13.5, 13.3 and 3.5 points; localization loss near zero. Tesseract is camera-limited, RapidOCR-rec recognizer-limited (ranks 71.7% even on clean crops).
- Whitelists: on clean crops they lift Tesseract names (94.4% to 98.6%) and drop ranks (100% to 93.3%). Routing per kind is a hypothesis to test on photos.
- Artefact: under simulated moire 0.6 and 1.0 the true-geometry mode scores below ArUco (-6.0 and -10.6 points). The synthetic stripe grid interacts with resampling phase, so true geometry is not an upper bound when aliasing is simulated. Another reason not to lean on synthetic sweeps.
- Ladder: Tesseract also misreads some of the largest bold names on clean digital crops ("Nova155" as "Noval155"), which made "every larger size reliable" return none. Added a reference-relative measure, the smallest size where the camera stops limiting (pipeline within 10 points of the reference at that size and all larger). Simulated: about 7-9 camera px digit height without blur, higher with tilt and blur.
- Decision: no engine choice from simulation. Pilot-0 next. E003's "A-train-1 on hold" is superseded (ADR-001 amendment 8).

## E010: independent verification (2026-12-03)
- Kevin asked for named sub-agents with models chosen to save credits. `docs-checker` (Haiku) found 9 stale or inconsistent doc statements, no banned dashes, and no CLI mismatches; fixed. `results-verifier` (Sonnet) recomputed every mode summary, error-budget point estimate, per-condition exact match and ladder cell from the stored predictions with its own code (no `ocrbench` import): all PASS, 0 mismatches; reference rows consistent across conditions.

## E011: Pilot-0 tooling (2026-12-03)
- Added `scripts/setup_mac.sh` (Tesseract, venv, HEIC, Apple Vision, checks, Pilot-0 folders), `ocrbench doctor` (one test read per engine), `ocrbench pilot-setup` (exact block folders, SHOTLIST.md with per-block display commands, session.json) and `ocrbench pilot-check` (photo counts, card identity per photo, framing problems; no OCR).
- Found while testing a clean install: the dependency pin asked for RapidOCR >= 1.3, which pip cannot resolve, while every result so far used 1.2.3. Pinned `rapidocr-onnxruntime==1.2.3` so the Mac runs the tested engine and API.
- Checked 12 MP (4032x3024) simulated frames: markers are found in about 85 ms when all four corners are in frame; a close-up with a corner out of frame fails calibration, which is what `pilot-check` flags.

## E012: pilot-eval (2026-12-03)
- Added `ocrbench pilot-eval`: ingests a shot session once (split train), runs every available engine (tesseract, tesseract+wl, rapidocr-rec, applevision) in modes pipeline and reference on the Mac, writes results/runs/<session>_<engine>/ with REPORT.md plus results/<SESSION>_COMPARE.md; the top-level rig photo is skipped.
- Review before merge (Opus): ran `pilot-check` and `pilot-eval` end to end on a simulated 32-photo session saved as 12 MP HEIC with a rig photo and real engines (`tesseract+wl`, `rapidocr-rec`): ingest, evaluation, rig-photo skip, reports and the per-distance ladder table all worked (about 35 s here). Found and fixed: `pilot-check` said READY although photos with 2 of 4 corner markers could not be used. Now 1-3 markers found means RETAKE (card cut off or covered) and blocks the verdict; 0 markers or an unreadable id are kept as data.
