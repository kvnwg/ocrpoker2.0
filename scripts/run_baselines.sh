#!/usr/bin/env bash
# v0 batch. Only the first two runs completed (the goldens); the rest were cancelled on
# 2026-12-03 (RESEARCH_LOG E002): preprocessing is to be decided on physical held-out data.
# Sequential on purpose: concurrent runs would contaminate latency/CPU measurements.
set -u
cd "$(dirname "$0")/.."
export PYTHONPATH=src
R=results/runs
run() { name=$1; shift; echo "[$(date +%T)] start $name"; python3 -m ocrbench.cli sim-benchmark "$@" --out $R/$name >/dev/null 2>$R/$name.err || echo "FAILED $name"; echo "[$(date +%T)] done $name"; }
mkdir -p $R
run dev_tesseract_basic     --engine tesseract    --preproc basic --split dev --n 12
run dev_rapidocrrec_basic   --engine rapidocr-rec --preproc basic --split dev --n 12
run dev_rapidocrfull_clean  --engine rapidocr     --preproc basic --split dev --n 12 --axes clean
for pp in none otsu clahe; do
  run abl_tesseract_$pp     --engine tesseract    --preproc $pp --split dev --n 8 --axes clean,tilt,blur,glare
  run abl_rapidocrrec_$pp   --engine rapidocr-rec --preproc $pp --split dev --n 8 --axes clean,tilt,blur,glare
done
run abl_rapidocrrec_basic   --engine rapidocr-rec --preproc basic --split dev --n 8 --axes clean,tilt,blur,glare
run abl_tesseract_basic     --engine tesseract    --preproc basic --split dev --n 8 --axes clean,tilt,blur,glare
echo ALLDONE
