#!/usr/bin/env bash
# v1 SIMULATED benchmarks (ADR-001 M2 acceptance at full scale). Inference only: metrics and
# reports come from `ocrbench report` over the stored predictions.
# Sequential on purpose: concurrent runs distort latency and CPU measurements.
set -u
cd "$(dirname "$0")/.."
export PYTHONPATH=src
R=results/runs
run() { name=$1; shift; echo "[$(date +%T)] start $name"; python3 -m ocrbench.cli bench "$@" --out "$R/$name" > "$R/$name.log" 2>&1 || echo "FAILED $name"; echo "[$(date +%T)] done $name"; }
mkdir -p "$R"
run v1_sim_dev_tesseract-wl        --engine tesseract+wl --split dev --n 12
run v1_sim_dev_tesseract           --engine tesseract    --split dev --n 12
run v1_sim_dev_rapidocr-rec        --engine rapidocr-rec --split dev --n 12
run v1_sim_dev_ladder_tesseract-wl --engine tesseract+wl --family ladder --split dev --n 6 --axes smallscale,blur,tilt
run v1_sim_dev_ladder_rapidocr-rec --engine rapidocr-rec --family ladder --split dev --n 6 --axes smallscale,blur,tilt
echo ALLDONE
