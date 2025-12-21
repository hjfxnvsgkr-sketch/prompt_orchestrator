#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DESKTOP_DIR="$SCRIPT_DIR/desktop"
VENV="$DESKTOP_DIR/.venv"

# Prefer Python 3.11 to avoid macOS 26.1 signature issues on stdlib .so files (e.g., unicodedata).
PYTHON_BIN="${PYTHON_BIN:-/opt/homebrew/bin/python3.11}"
if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="$(command -v python3.11 || true)"
fi
if [[ -z "$PYTHON_BIN" || ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="$(command -v python3 || true)"
fi
if [[ -z "$PYTHON_BIN" || ! -x "$PYTHON_BIN" ]]; then
  echo "ERROR: python3.11 (or python3) not found on PATH." >&2
  exit 1
fi

"$PYTHON_BIN" -m venv "$VENV"
source "$VENV/bin/activate"

pip install --upgrade pip
pip install -r "$SCRIPT_DIR/requirements.txt" -r "$DESKTOP_DIR/requirements.txt" pyinstaller

pyinstaller "$SCRIPT_DIR/PromptOrchestrator.spec" \
  --noconfirm \
  --distpath "$DESKTOP_DIR/dist" \
  --workpath "$DESKTOP_DIR/build"

deactivate

echo "Build complete. Check $DESKTOP_DIR/dist/PromptOrchestrator.app"
