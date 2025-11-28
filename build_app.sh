#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DESKTOP_DIR="$SCRIPT_DIR/desktop"
VENV="$DESKTOP_DIR/.venv"

python3 -m venv "$VENV"
source "$VENV/bin/activate"

pip install --upgrade pip
pip install -r "$SCRIPT_DIR/requirements.txt" -r "$DESKTOP_DIR/requirements.txt" pyinstaller

pyinstaller "$DESKTOP_DIR/main.py" \
  --paths "$SCRIPT_DIR" \
  --noconfirm \
  --windowed \
  --name PromptOrchestrator \
  --specpath "$DESKTOP_DIR" \
  --distpath "$DESKTOP_DIR/dist" \
  --workpath "$DESKTOP_DIR/build" \
  --add-data "$SCRIPT_DIR/kiosk:kiosk" \
  --collect-all tools \
  --collect-all fastapi \
  --collect-all starlette

deactivate

echo "Build complete. Check $DESKTOP_DIR/dist/PromptOrchestrator.app"
