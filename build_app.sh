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

STOREKIT_SWIFT="$DESKTOP_DIR/storekit_entitlements.swift"
STOREKIT_BIN="$DESKTOP_DIR/storekit_entitlements"
if [[ -f "$STOREKIT_SWIFT" ]]; then
  if ! xcrun --find swiftc >/dev/null 2>&1; then
    echo "ERROR: swiftc not found (xcrun). Install Xcode/CLT to build StoreKit helper." >&2
    exit 1
  fi
  echo "Building StoreKit entitlements helper..."
  xcrun swiftc -parse-as-library "$STOREKIT_SWIFT" -o "$STOREKIT_BIN"
  if [[ ! -x "$STOREKIT_BIN" ]]; then
    echo "ERROR: StoreKit helper did not build at $STOREKIT_BIN." >&2
    exit 1
  fi
fi

pyinstaller "$SCRIPT_DIR/PromptOrchestrator.spec" \
  --noconfirm \
  --distpath "$DESKTOP_DIR/dist" \
  --workpath "$DESKTOP_DIR/build"

deactivate

APP_BUNDLE="$DESKTOP_DIR/dist/PromptOrchestrator.app"
if [[ -x "$STOREKIT_BIN" && -d "$APP_BUNDLE" ]]; then
  TARGET_DIR="$APP_BUNDLE/Contents/Resources/desktop"
  mkdir -p "$TARGET_DIR"
  cp "$STOREKIT_BIN" "$TARGET_DIR/storekit_entitlements"
  chmod 755 "$TARGET_DIR/storekit_entitlements"
fi

echo "Build complete. Check $DESKTOP_DIR/dist/PromptOrchestrator.app"
