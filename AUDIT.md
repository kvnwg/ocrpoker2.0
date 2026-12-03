# AUDIT.md

## Repository audit (2026-12-03)

`kvnwg/ocrpoker2.0` was **empty** (no commits, no files) when work began. There was no existing OCR, calibration, dataset or test code to audit, preserve or reuse. Nothing in this repository is a port of earlier work; none was claimed to be.

Earlier work referenced in conversation (PokerScribe, `kvnwg/pokerscribe`, a macOS table reader) was **not accessible** in this session (the attach was declined) and has **not been audited**. Its calibration and OCR components may be better than what is here. Until it is audited:

- Treat `ocrbench` as a measurement harness, not as a replacement for existing recognition code.
- The harness is engine-agnostic: an existing recogniser plugs in by subclassing `ocrbench.ocr.base.OCREngine` (one method, `recognize(crop, kind) -> (text, confidence)`), and existing calibration can be benchmarked by wrapping it behind `calibration.calibrate`'s `Calibration` result.

### Outcome (2026-12-03)
Read access to `kvnwg/OCRpoker` and `kvnwg/pokerscribe` was declined, and Kevin chose to run our own testing. The audit therefore rests only on the transferred findings summary (secondhand, not reproduced). No code was reused. Consequences:
- No earlier physical images or labels are imported; Pilot-0 is the first physical measurement.
- Methodology the summary describes is adopted by design rather than by code: known-geometry condition (our `oracle_geometry` mode), grouping by recording session, field and record accuracy, coverage, confident errors, missing detections, character error rate, confidence calibration.
- Where our numbers are compared with the earlier ones, BENCHMARKS.md keeps them in a separate secondhand table; datasets and metric definitions differ.

## Transferred findings (2026-12-03, secondhand)
Kevin supplied a findings summary of PokerScribe's physical iPhone report and OCRpoker's synthetic baseline (logged as P1-P3 in RESEARCH_LOG.md). It contained no code by design. Two consequences for this repo:
- OCRpoker already has an evaluator with manifests, immutable dataset versions, session/interface-family grouping, known-geometry conditions and largely the same metrics. This repo's v0 harness overlaps it without having audited it. Reuse vs clean-room is an open decision (ADR-001, section 6).
- Its results show localization as a major loss, which v0 cannot measure because fiducials do the localization. This drove ADR-001.

## Environment audit
| Item | Value |
|---|---|
| Sandbox | Linux x86_64, 2 vCPU, 8 GB RAM, no GPU |
| Python / OpenCV / NumPy | 3.13 / 5.0 / 2.5 |
| OCR engines installed | Tesseract 5.3.4, RapidOCR-ONNX 1.2.3 |
| Not installed here | PaddleOCR (heavy; planned for Mac), Apple Vision (macOS only; adapter written, untested) |
| Target machine | Apple M3, 8 GB (not available in this session) |
