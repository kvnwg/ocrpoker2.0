#!/usr/bin/env bash
# Rebuild every report from stored predictions. No inference: safe to rerun any time.
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=src
R=results/runs
runs=()
for d in "$R"/*/; do
  d=${d%/}
  [ -f "$d/manifest.json" ] || [ -f "$d/summary.json" ] || continue
  runs+=("$d")
  if [ -f "$d/manifest.json" ]; then
    python3 -m ocrbench.cli report "$d" --out "$d/REPORT.md" >/dev/null
    python3 -m ocrbench.cli calib-compare "$d" --out "$d/CALIBRATION.md" >/dev/null
  fi
done
python3 -m ocrbench.cli report "${runs[@]}" --compare --out results/COMPARE.md >/dev/null
echo "reports rebuilt for ${#runs[@]} runs; comparison in results/COMPARE.md"
