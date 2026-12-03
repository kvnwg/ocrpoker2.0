# ADR-001: Architecture v2

Status: **accepted with amendments** (Kevin, 2026-12-03). Proposed the same day.
Scope: OCR research on physical iPhone imagery of controlled displays and the authorized GGPoker Testing Hub (RA-2026-001). Offline only.

## Amendments on acceptance (2026-12-03)
1. **Order.** M0, then the OCRpoker audit, then M1 and M2, then a small physical pilot (Pilot-0). Measured physical losses decide what is built after that. M3 to M7 are deferred until data justifies them.
2. **Storage.** No SQLite. v0 already stored every raw prediction as JSONL; v1 formalises that (schema version, manifest, raw engine text, v0 adapter). Revisit only if cross-run queries become painful.
3. **Freeze.** Tag `v0-freeze` exists locally; this session's git proxy refuses tag pushes (HTTP 403), so the freeze is published as branch `archive/v0-freeze` (same commit as `main`, d8cd0f9).
4. **Audit.** Read access to OCRpoker and PokerScribe was declined; Kevin chose to run our own testing. No code was reused; the transferred findings are used as secondhand priors only (RESEARCH_LOG P1-P3).
5. **Calibration.** Methods are compared now (simulated); the permanent choice waits for physical train and val sessions.
6. **Pulled forward as a measurement, not architecture:** the small-text ladder as a second fixture family (own ArUco ids 4-7, so table fixtures stay byte-identical).
7. **Deferred:** marker-free localizer (M3), out-of-process engine workers and the Swift Apple Vision worker (M4), fixture families as data files (M5, beyond the ladder), guided session runner and EXIF time matching (M6), Testing Hub layout profiles (M7).
8. **Collection is not held.** Section 5 below is superseded: Pilot-0 is shot first with the current cards, then A-train-1 and the other sessions with a shot list adjusted from Pilot-0. Section 6's open decisions are resolved by amendments 1, 3 and 4.

Sections 1 to 7 below are the proposal as written on 2026-12-03, kept unchanged as a record (for example its test count and "nothing is committed yet" describe the state at that time).

## 1. Review of v0 (what exists today)

v0 is a working harness: fiducial fixtures with test patches, simulated degradations, ArUco calibration, image-quality instruments, four OCR adapters, a shared scoring policy with confidence metrics, session ingest with provenance and leakage checks, 30 passing tests, docs and a collection protocol. Two simulated dev baselines exist (`results/runs/dev_tesseract_basic`, `dev_rapidocrrec_basic`). Nothing is committed yet.

### Problems, ranked by how much they would cost later

1. **The fiducials are the pipeline, so the hardest real problem is never tested.** v0 finds the screen with ArUco markers. Testing Hub photos have no markers. The transferred OCRpoker findings show localization was the dominant loss (Tesseract 21.4% with ground-truth geometry vs 3.7% with detected geometry). In v0's simulated run, calibration failed **0%** of the time in every condition, including blur sigma 3.5 and 0.25x scale. The instrument hides the failure mode we most need to measure.
2. **Two unrelated evaluation paths.** Fixtures: decode an id, look up truth. Testing Hub: a human draws a polygon around every field in every photo. That is the most expensive possible labelling scheme and shares no code with Track A.
3. **No error attribution.** One monolithic `evaluate_frame` cannot say whether a miss came from localization, cropping, optics, preprocessing, OCR or parsing.
4. **Unfair engine comparison.** Tesseract receives per-field character whitelists; RapidOCR gets none. Field grammar must be a shared stage, applied identically.
5. **Metrics computed at run time.** Changing a metric (as happened with confidence calibration today) means re-running OCR. Predictions should be the stored record; metrics should be pure functions over them.
6. **No uncertainty.** No confidence intervals anywhere. With 216 fields per condition, differences such as "jpeg10 beats jpeg60" (95.8% vs 93.1%) are noise, and the report invites over-reading them.
7. **Engines run in-process.** Memory and CPU mix across engines; Apple Vision through pyobjc is fragile; no timeouts or crash isolation. pytesseract spawns a process per crop (73 ms per crop, 1.4 s per 17-field frame).
8. **One engine for every field type.** Simulated per-kind results are complementary: amounts 96.1% (RapidOCR-rec) vs 86.1% (Tesseract); ranks 75.8% vs 84.7%. Single-glyph card ranks are a poor fit for general OCR in both.
9. **Fixtures do not probe the known weak point.** All fixture text is 30-32 px. Prior physical runs found small text failed most. There is no text-size ladder.
10. **Inconsistent handling of unidentified and unlabelled frames.** Uncalibrated physical frames are counted in exact-match but not in character accuracy (empty truth); unlabelled Testing Hub frames are silently skipped (selection bias).
11. **Too much weight on simulated sweeps**, with a less diverse generator than OCRpoker already had (1 layout vs 8 interface families).
12. **Parallel to OCRpoker's evaluator without an audit.** Per the findings transfer it already has manifests, immutable dataset versions, known-geometry conditions and the same metrics.
13. Minor: dead code in `degrade._homography` (`rng.uniform(...) * 0`, kept for now because removing it changes simulated frames and the golden numbers); `id_mismatch` recorded but unused.

### Worth keeping
Fixture rendering and the self-identifying id strip, the camera instruments (slanted edge, ramp, moire, glare), the scoring policy, confidence metrics, provenance validation, per-session immutable splits and leakage checks, HEIC/EXIF loading, and the collection protocol's session structure. v2 keeps these. It replaces the spine, not the organs.

## 2. Decision

### 2.1 One data model for both tracks: the paired sample
```
Sample:
  sample_id          sha256 of the photo
  photo              path (physical or simulated)
  reference          digital reference: rendered fixture, or Testing Hub screenshot of the same state
  labels             fields in REFERENCE coordinates: name, kind, polygon, text, legible, group
  geometry_gt        photo -> reference homography when known (ArUco on fixtures; verified registration or 4 clicks on Testing Hub)
  source, session_id, split, capture_meta (setup tags, EXIF, display-log match)
```
Track A and Track B become the same code path. Labels live once on the reference, never per photo.

### 2.2 Fiducials become ground truth, not the method
On fixtures, ArUco gives sub-pixel geometry. v2 uses it to **score** marker-free localizers (with the markers masked out of their input), which is exactly what the Testing Hub needs. Track A becomes a localization benchmark as well as an optics benchmark.

### 2.3 Explicit stages with oracle injection
```
localize -> register -> extract -> enhance -> recognize -> decode -> (fuse, video only)
```
| Stage | Job | Methods (initial) | Oracle |
|---|---|---|---|
| localize | find the screen/window quad in the photo | template registration on static regions; screen-quad detector; ArUco (fixtures only) | geometry_gt |
| register | map rectified screen to layout coordinates | identity (fixtures); layout profile + feature refinement (Testing Hub) | labels' reference coords |
| extract | crop and rectify each field | margin, upsampling options | n/a |
| enhance | optional image ops | composable list: polarity, CLAHE, Otsu, denoise, deglare... | none applied |
| recognize | text + confidence (+ alternatives where the engine provides them) | engine workers, routed per field kind | n/a |
| decode | shared field grammar: formats like `1,250`, `12.5K`, currency symbols, card ranks | regex/alphabet constraints, validity flag | n/a |
| fuse | temporal consensus across video frames | later | screen-recording timeline |

Any stage can be replaced by its oracle. Every report then includes an **error budget** on real photos:
- full pipeline,
- with oracle geometry (localization loss = difference),
- OCR on the **digital reference crop** of the same field (camera/optics loss = difference; remaining error = recognizer ceiling).

The paired sample is what makes the third line possible: every physical field has a pixel-perfect twin.

### 2.4 Recognition
- **Routing per field kind**, chosen on dev data and confirmed on held-out: e.g. amounts to one engine, names to another, ranks and suits to a glyph classifier (template matching against the deck style; evaluated like any other recognizer, not a trained network).
- **Engines as out-of-process workers** behind one batch JSON-lines protocol: Python worker for Tesseract/RapidOCR/PaddleOCR (ONNX Runtime, CoreML provider on the M3), a small Swift CLI worker for Apple Vision on macOS. Each worker reports its own RSS and CPU; timeouts and crashes are isolated; the same interface runs on Windows.
- Engine-specific hints (Tesseract whitelists) become **separately named variants**, never the default comparison.
- **Per-engine, per-kind confidence calibration** (isotonic, fitted on train sessions only) in the decode stage. A fixed 0.5 rejection threshold is not comparable across engines: in the simulated goldens, Tesseract confidence separates correct from wrong reads well (AUROC 0.94) while RapidOCR-rec barely does (AUROC 0.56; mean 0.71 correct vs 0.72 wrong), echoing the transferred Apple Vision physical finding.

### 2.5 Results: predictions are the source of truth
- SQLite (standard library, single file): `runs` (manifest: pipeline config hash, dataset version, engine versions, git commit, machine profile) and `predictions` (one row per sample x field x run, with raw text, decoded text, confidence, per-stage timings and errors).
- Metrics are pure functions/queries: field and record accuracy, CER, missing, rejection, confident-incorrect, AUROC/ECE, risk-coverage, latency p50/p95/p99, resources, all sliceable by setup tags (distance, angle, light, text size) and stage.
- **Bootstrap confidence intervals** clustered by frame (and by session for cross-session claims) on every headline number.
- Stage outputs cached by (input hash, stage config hash) so changing a later stage does not recompute earlier ones.
- Held-out access stays explicit and logged.

### 2.6 Instruments
- Fixture **families as data** (JSON specs: fonts, sizes, colours, number formats), so new families do not need code.
- A **text-size ladder** on every fixture (digits and letters from about 8 px to 32 px) to measure the smallest readable size per distance, angle and light. This is the feasibility number for the Testing Hub.
- Existing patches (edge, ramp, moire, white) kept.

### 2.7 Capture: guided sessions and automatic labelling
- `ocrbench session run <plan>` walks through every block with on-screen prompts ("Block 2: phone at 70 cm, lock AE/AF, press space"), cycles fixtures with fixed durations and logs times. One command per session.
- A **clock-sync slide** (large clock plus timestamp) at the start and end; photographing it measures the phone-to-Mac clock offset from EXIF.
- Ingest matches each photo's EXIF time to the display log, so photos are labelled with block, setup and fixture even when the id strip is unreadable, and no manual folder naming is needed. Unidentified frames are reported, never silently dropped.

### 2.8 Testing Hub labelling
- **Layout profile**, annotated once per table type and window size on a clean screenshot: field polygons, kinds, grammars.
- **Values** per state from hand-history export if the Hub provides it; otherwise best-engine OCR on the clean screenshot plus a quick confirm/correct pass.
- **Photo-to-screenshot geometry** by automatic registration on static UI, shown as an overlay for a glance check; 4-click fallback.
- Human time per photo: seconds, not minutes.

### 2.9 Boundaries (unchanged, enforced by design)
Offline and file-based first. No input automation and no strategy or decision module in this repository; its output is text plus confidence. Testing Hub data requires the provenance block; public gameplay is out of scope.

## 3. Module mapping (v0 to v2)
| v0 | v2 |
|---|---|
| `layout.py`, `fixtures.py` | `data/fixtures/` families as data + ladder; id strip kept |
| `degrade.py` | `sim/` for CI regression and future augmentation only |
| `calibration.py` | `stages/localize/aruco.py` (ground-truth provider and one localizer); geometry metrics kept |
| `quality.py` | `instruments/quality.py` unchanged |
| `ocr/base.py` preprocessors | `stages/enhance.py` op registry |
| `ocr/base.py normalize` | `stages/decode.py` shared grammars |
| `ocr/engines.py` | `recognizers/` workers + routing; Swift Apple Vision worker |
| `evaluate.py` | split into runner, `eval/store.py` (SQLite), `eval/metrics.py` (+ CIs, attribution) |
| `confidence.py` | `eval/metrics.py` |
| `capture.py` | `capture/` + `capture/sync.py` (EXIF to display log) |
| `display.py` | `capture/session_runner.py` (guided) |
| `dataset.py` | kept; adds dataset and label versions |
| `session_eval.py` | removed; unified runner over Samples |
| `report.py` | rebuilt on the store; error budget and CIs |

## 4. Migration plan (each step has an acceptance check)
| Step | Work | Accept when |
|---|---|---|
| M0 | Freeze v0 on a branch; keep golden runs | branch pushed, goldens stored |
| M1 | Sample/Prediction types, SQLite store, metrics with bootstrap CIs | goldens reproduced exactly from stored predictions |
| M2 | Stage interfaces, oracle injection, digital-reference ceiling, shared grammar | error-budget report on simulated data; Tesseract with and without whitelist both reported |
| M3 | Marker-free localizer v1 (template registration, screen-quad fallback) | corner error vs ArUco ground truth reported, simulated then physical |
| M4 | Engine workers (Python); Swift Apple Vision worker on the Mac | predictions match in-process within tolerance; per-engine RSS isolated |
| M5 | Fixture families + text ladder; protocol fixtures regenerated | ladder scored per size |
| M6 | Guided session runner, clock-sync slide, EXIF matching | dry run on the Mac with a handful of photos |
| M7 | Testing Hub layout profile + confirm/correct tool | after the Hub answers on screenshots and hand-history export |

## 5. Impact on the collection protocol
- Hold `A-train-1` until M5/M6, so it is shot with the final fixtures.
- Manual folder naming goes away (time matching replaces it); add the clock-sync photo at the start and end of each session; keep each fixture on screen 5 s or more.
- Track B labelling drops to one layout profile, a value source and occasional 4-click fixes.

## 6. Open decisions for Kevin
1. Go-ahead for v2 and for committing v0 to a branch first.
2. OCRpoker: give read-only access so its evaluator and manifests can be audited and reused where better, or stay clean-room here.
3. If the PokerScribe physical run images and their labels still exist, importing them is the fastest route to a first physical baseline.

## 7. Risks
- Template registration may struggle on low-texture UI; screen-quad fallback and 4-click fallback cover it, and the error budget will show it.
- The Swift worker needs Xcode command-line tools on the Mac.
- Clock sync depends on EXIF sub-second time; the sync slide measures the offset rather than assuming it.
