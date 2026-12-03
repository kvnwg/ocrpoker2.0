# ARCHITECTURE.md

Independent, separately testable modules under `src/ocrbench/`:

| Module | Responsibility | Depends on |
|---|---|---|
| `layout.py` | Canonical fixture geometry, regions, patches, id strip, split id ranges | none |
| `fixtures.py` | Deterministic fixture rendering, ground truth, id decode (dev/heldout word pools are disjoint) | layout |
| `display.py` | Show/export fixtures for physical capture; display log | fixtures |
| `degrade.py` | **Simulated** camera artefacts: perspective, glare, moire, blur, exposure, noise, JPEG | none |
| `calibration.py` | ArUco homography, residual, geometry metrics (keystone, aspect error, corner angle, px per canvas px) | layout |
| `quality.py` | Slanted-edge rise, ramp separation, moire low-frequency RMS, glare vs reference, hunting statistics | layout |
| `ocr/` | `OCREngine` interface, shared preprocessors and normalisation, adapters (Tesseract, RapidOCR full and rec-only, PaddleOCR, Apple Vision) | none |
| `evaluate.py` | Frame/field scoring, confidence/rejection policy, latency percentiles, memory and CPU, held-out log | all above |
| `capture.py` | HEIC/EXIF loading, live UVC capture, video frames | none |
| `dataset.py` | Session ingest, provenance validation, immutable splits, leakage checks, annotation schema | capture |
| `session_eval.py` | Evaluate recorded physical sessions (fixture or Testing Hub annotated) | evaluate, dataset |
| `report.py`, `cli.py` | Markdown reports, command line | |

## Pipeline for a frame
`load -> detect markers -> homography (>=3 markers) -> warp to canonical -> decode fixture id -> crop regions -> preprocess -> OCR engine -> shared normalisation -> score`

Testing Hub frames have no fiducials: they use human polygon annotations, rectified per field, then the same preprocess/OCR/normalise/score path.

## Scoring policy (identical for every engine)
- `missing`: normalised output empty (or calibration/id/OCR failure).
- `rejected`: missing, or confidence < 0.5.
- `confident incorrect`: not rejected, wrong, confidence >= 0.8.
- Raw confidence is stored per field so thresholds can be re-derived (risk-coverage curves) without re-running.
- Engine-internal score filtering is disabled so only the shared policy applies.

## Resource measurement
Process-tree RSS sampled at 10 ms (includes subprocess engines such as Tesseract), CPU time including children, engine load time and load RSS delta reported separately from per-crop latency. GPU is not used or measured. Run one engine per process for clean numbers.

## Cross-platform notes
macOS (Apple Silicon) and Windows: `opencv-python`, `Pillow`, `psutil`, `rapidocr-onnxruntime` are pure pip. Tesseract needs the binary (`brew install tesseract` / UB-Mannheim installer, `TESSERACT_CMD` env var). HEIC needs `pillow-heif`. Apple Vision needs `pyobjc-framework-Vision` (macOS only). Live capture uses AVFoundation on macOS and DirectShow on Windows.
