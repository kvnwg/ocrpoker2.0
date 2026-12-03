# AUDIT.md

## Repository audit (2026-12-03)

`kvnwg/ocrpoker2.0` was **empty** (no commits, no files) when work began. There was no existing OCR, calibration, dataset or test code to audit, preserve or reuse. Nothing in this repository is a port of earlier work; none was claimed to be.

Earlier work referenced in conversation (PokerScribe, `kvnwg/pokerscribe`, a macOS table reader) was **not accessible** in this session (the attach was declined) and has **not been audited**. Its calibration and OCR components may be better than what is here. Until it is audited:

- Treat `ocrbench` as a measurement harness, not as a replacement for existing recognition code.
- The harness is engine-agnostic: an existing recogniser plugs in by subclassing `ocrbench.ocr.base.OCREngine` (one method, `recognize(crop, kind) -> (text, confidence)`), and existing calibration can be benchmarked by wrapping it behind `calibration.calibrate`'s `Calibration` result.

### To complete this audit
Provide the PokerScribe code (push the relevant folders into this repo under `legacy/`, or connect the local checkout). The audit will then list modules, OCR approach, calibration method, platform assumptions (macOS-only code), test coverage and reusable parts, and benchmark them with the same harness before anything is replaced.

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
