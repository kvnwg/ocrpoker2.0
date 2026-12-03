#!/usr/bin/env bash
# Re-runs the two v0 simulated dev goldens with the v0 runner (tag v0-freeze).
# Predictions are deterministic; latency/CPU/memory are machine-specific and will differ.
# Compare predictions, not timings. Sequential on purpose (concurrent runs distort timings).
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
OUT=${1:-results/repro}
python3 -m ocrbench.cli sim-benchmark --engine tesseract    --preproc basic --split dev --n 12 --out "$OUT/dev_tesseract_basic"
python3 -m ocrbench.cli sim-benchmark --engine rapidocr-rec --preproc basic --split dev --n 12 --out "$OUT/dev_rapidocrrec_basic"
