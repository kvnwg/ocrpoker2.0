#!/usr/bin/env bash
# One-time setup on the Mac (Apple Silicon or Intel). Safe to run again.
# Installs Tesseract (Homebrew), a Python virtual environment with ocrbench, iPhone HEIC support
# and Apple Vision, then checks the install and creates the Pilot-0 folders.
# Usage, from the repository folder:  bash scripts/setup_mac.sh
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "This script is for macOS. On Windows: install Python 3.10+, Tesseract (UB-Mannheim installer),"
  echo "then: python -m venv .venv && .venv\\Scripts\\activate && pip install -e .[dev]"
  exit 1
fi

if ! command -v brew >/dev/null 2>&1; then
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    [[ -x "$b" ]] && eval "$("$b" shellenv)" && break
  done
fi
if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew is not installed. Install it with the command below (it asks for your Mac password),"
  echo "then run this script again:"
  echo '  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
  exit 1
fi

echo "== Tesseract"
brew list tesseract >/dev/null 2>&1 || brew install tesseract
brew list ffmpeg >/dev/null 2>&1 || brew install ffmpeg   # video-eval --decode hlg-sdr

echo "== Python"
PY=""
for cand in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
    PY="$(command -v "$cand")"; break
  fi
done
if [[ -z "$PY" ]]; then
  brew install python@3.12
  PY="$(brew --prefix)/bin/python3.12"
fi
echo "using $PY ($("$PY" --version))"

if [[ ! -d .venv ]]; then "$PY" -m venv .venv; fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -e ".[mac,dev]"

echo "== Check"
ocrbench doctor
python -m pytest -q -m "not ocr" | tail -2

echo "== Pilot-0 folders"
ocrbench pilot-setup >/dev/null
echo "Created sessions/A-pilot-0 with one folder per block. The shot list is in sessions/A-pilot-0/SHOTLIST.md"
echo
echo "Next, in every new Terminal window first run:   source .venv/bin/activate"
echo "Then follow sessions/A-pilot-0/SHOTLIST.md, and finish with:   ocrbench pilot-check"
