#!/usr/bin/env bash
set -eo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DIST_DIR="$SCRIPT_DIR/dist"
APP_PATH="$DIST_DIR/PromptOrchestrator.app"
DMG_PATH="$DIST_DIR/PromptOrchestrator.dmg"
IDENTITY="${CODESIGN_IDENTITY:-}"
ENTITLEMENTS="${CODESIGN_ENTITLEMENTS:-}"
APPLE_ID="${NOTARY_APPLE_ID:-}"
TEAM_ID="${NOTARY_TEAM_ID:-}"
APP_PW="${NOTARY_APP_SPECIFIC_PW:-}"

if [[ ! -d "$APP_PATH" ]]; then
  echo "App bundle not found at $APP_PATH. Run build_app.sh first." >&2
  exit 1
fi

# 1) Sign the .app before creating the DMG so the DMG contains the signed bundle.
ENTITLEMENTS_FLAG=()
if [[ -n "$IDENTITY" ]]; then
  if [[ -n "$ENTITLEMENTS" && -f "$ENTITLEMENTS" ]]; then
    ENTITLEMENTS_FLAG=(--entitlements "$ENTITLEMENTS")
  fi
  codesign --deep --force --options runtime --sign "$IDENTITY" "${ENTITLEMENTS_FLAG[@]}" "$APP_PATH"
  codesign --verify --deep --strict --verbose=2 "$APP_PATH"
fi

# 2) Build the DMG from the signed app.
rm -f "$DMG_PATH"
hdiutil create -volname "PromptOrchestrator" -srcfolder "$APP_PATH" -ov -format UDZO "$DMG_PATH"
echo "Created DMG at $DMG_PATH"

# Optional: sign the DMG container itself when identity is available.
if [[ -n "$IDENTITY" ]]; then
  codesign --force --sign "$IDENTITY" "$DMG_PATH"
fi

# 3) Notarize + staple when creds exist.
if [[ -n "$APPLE_ID" && -n "$TEAM_ID" && -n "$APP_PW" ]]; then
  xcrun notarytool submit "$DMG_PATH" --apple-id "$APPLE_ID" --team-id "$TEAM_ID" --password "$APP_PW" --wait
  xcrun stapler staple "$DMG_PATH"
fi
