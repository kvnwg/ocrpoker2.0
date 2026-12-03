# ARCHITECTURE.md (v1, ADR-001 M1 and M2)

Status tags: **implemented** (code and tests), **simulated-validated**, **physically validated**. Nothing is physically validated yet.

## Principle
Inference writes predictions; metrics read predictions. No number in a report is computed during inference, so any metric, policy or slice can be recomputed from a stored run without rerunning OCR (Kevin's v2 approval: store raw predictions so metrics can be recalculated without rerunning inference).

## Data flow
```
Sample (simulated or physical photo)
  -> localize      ArUco (or oracle: true homography, simulated only)
  -> warp          to canonical fixture space
  -> identify      decode the fixture id strip (or oracle: true id)
  -> extract       crop each field region of the detected family
  -> enhance       optional image op (none / basic / otsu / clahe)
  -> recognize     engine routed per field kind
  -> decode        shared grammar: normalisation + format validity
  => frames.jsonl + predictions.jsonl + manifest.json   (store.py, schema v1)
  => metrics.py: summaries, bootstrap CIs, slices, error budget, confidence
  => report.py / calib_methods.py: markdown
```

## Modes (oracle injection)
| Mode | Geometry | Fixture id | Crops from | Answers |
|---|---|---|---|---|
| `pipeline` | localizer | decoded | camera frame | what the system does |
| `oracle_geometry` | true homography | true | camera frame | loss caused by localization and identification |
| `reference` | none | true or decoded | clean digital fixture | recognizer ceiling; loss caused by the camera |

Error budget: camera loss = reference - oracle_geometry; localization+identification loss = oracle_geometry - pipeline. Physical photos have no true homography, so their budget is reference vs pipeline (camera plus localization) until a marker-free localizer is scored against ArUco (deferred M3).

## Modules (`src/ocrbench/`)
| Module | Role | Status |
|---|---|---|
| `layout.py` | canvas, regions, patches, id strip, fixture families (`table` ids 0-3, `ladder` ids 4-7) | implemented |
| `fixtures.py` | deterministic rendering and ground truth per family; dev/heldout id ranges with disjoint word pools | implemented |
| `degrade.py` | simulated camera artefacts; `apply_with_geometry` returns the true homography | implemented |
| `calibration.py` | ArUco detection per family, homography, geometry metrics | implemented |
| `quality.py` | slanted edge, ramp, moire, glare, hunting statistics | implemented, not physically validated |
| `ocr/` | engine adapters: `tesseract`, `tesseract+wl` (v0 whitelists), `rapidocr`, `rapidocr-rec`, `paddleocr`, `applevision` | first four run here; last two untested |
| `grammar.py` | decode stage: `v0` (normalise) and `fixture-v1` (normalise + validity) | implemented |
| `stages.py` | localizers, oracle geometry, corner error, warp, identify, extract, per-kind recognizer routing | implemented |
| `samples.py` | `Sample` model; simulated samples (v0 seeding) and physical controlled-fixture sessions | implemented |
| `pipeline.py` | v1 runner, modes, reference cache, resources, held-out logging | implemented |
| `store.py` | v1 run format, v0 adapter, `redecode` (new grammar, no inference) | implemented |
| `metrics.py` | pure metrics, cluster bootstrap CIs, paired differences, by condition, by text size, error budget | implemented |
| `calib_methods.py` | raw, histogram, Platt, isotonic, per-kind variants, feature logistic; grouped cross-fitting | implemented |
| `report.py` | v1 markdown reports and comparisons (plus legacy v0 report) | implemented |
| `capture.py`, `display.py`, `dataset.py` | HEIC/EXIF, live capture, fixture display, ingest with provenance and leakage checks | implemented; display and ingest unvalidated on hardware |
| `runtime.py` | memory sampling (process tree), CPU time, environment, config hash, held-out log | implemented |
| `evaluate.py`, `session_eval.py` | legacy v0 runner (regenerates v0 goldens; Testing Hub annotation path until M7) | frozen |

## Run format v1
- `manifest.json`: schema_version 1, label, source (`simulated` / `physical-controlled-fixture` / `physical-testing-hub`), pipeline config and hash, engine versions and load cost, environment (incl. git commit), resources, default policy, samples summary, disclaimer.
- `frames.jsonl`: one row per (frame, mode): stage, localization record (incl. corner error vs truth when known), identification, quality, timings.
- `predictions.jsonl`: one row per (frame, mode, field): ground truth (or null when unknown), raw engine text, decoded text, validity, raw confidence, engine, stage, timings.
v0 runs are read through an adapter; the goldens are never rewritten.

## Metric definitions
See the docstring of `metrics.py`. Unidentified physical frames contribute no field rows but are counted in frame-level rates (`n_frames_without_truth`, `localize_fail_rate`, `id_fail_rate`, complete record).

## Uncertainty
95% percentile bootstrap resampling clusters: by default fixtures (every frame showing a fixture shares its text), optionally frames or sessions. Paired differences reuse the same resamples. Claims across sessions need session-level clustering and therefore several sessions.

## Engine comparison rules
- Fair baseline: no engine-specific hints (`tesseract`, `rapidocr-rec`). Hints are named variants (`tesseract+wl`).
- One shared grammar for every engine; engine-internal score filters disabled.
- Thresholds are not comparable across engines without calibration (see `calib_methods.py`).

## Cross-platform notes
macOS (Apple Silicon) and Windows: pip packages only, plus the Tesseract binary (`brew install tesseract` or the UB-Mannheim installer, `TESSERACT_CMD`). HEIC needs `pillow-heif`. Apple Vision needs `pyobjc-framework-Vision` (macOS only). Live capture uses AVFoundation on macOS and DirectShow on Windows.

## Boundary
Offline and file-based. Output is text plus confidence. No input automation, no strategy or decision module in this repository. Testing Hub data requires the provenance block (`dataset.py`); public gameplay is out of scope.
