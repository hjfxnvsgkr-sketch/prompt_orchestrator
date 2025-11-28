#!/usr/bin/env bash
set -euo pipefail

# Build a Mac App Store installer package from PromptOrchestrator.app in the current directory.
# - Ensures Info.plist has category and minimum OS keys.
# - Checks icon size, binary architecture, and installer certificate availability.
# - Creates PromptOrchestrator-MAS.pkg signed with the 3rd Party Mac Developer Installer cert.

APP_NAME="PromptOrchestrator.app"
PLIST_PATH="$APP_NAME/Contents/Info.plist"
RESOURCES_DIR="$APP_NAME/Contents/Resources"
EXECUTABLE_PATH="$APP_NAME/Contents/MacOS/PromptOrchestrator"
PKG_OUTPUT="PromptOrchestrator-MAS.pkg"
INSTALLER_CERT='3rd Party Mac Developer Installer: Umut Gulsen (B2ACRK58QR)'

if [[ ! -d "$APP_NAME" ]]; then
  echo "ERROR: $APP_NAME not found in the current directory." >&2
  exit 1
fi

if [[ ! -f "$PLIST_PATH" ]]; then
  echo "ERROR: Info.plist not found at $PLIST_PATH." >&2
  exit 1
fi

modified=()
warn() { echo "WARNING: $*" >&2; }

ensure_key() {
  local key="$1"
  local value="$2"
  if /usr/libexec/PlistBuddy -c "Print :$key" "$PLIST_PATH" >/dev/null 2>&1; then
    return 0
  fi
  /usr/libexec/PlistBuddy -c "Add :$key string $value" "$PLIST_PATH"
  modified+=("$key=$value (added)")
}

ensure_key "LSApplicationCategoryType" "public.app-category.productivity"
ensure_key "LSMinimumSystemVersion" "12.0"

if [[ ${#modified[@]} -gt 0 ]]; then
  echo "Plist changes:"
  for m in "${modified[@]}"; do
    echo "  - $m"
  done
else
  echo "Plist changes: none needed."
fi

# Icon check
icon_name=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIconFile' "$PLIST_PATH" 2>/dev/null || true)
if [[ -z "$icon_name" ]]; then
  warn "CFBundleIconFile is missing in Info.plist."
else
  [[ "$icon_name" != *.icns ]] && icon_name="$icon_name.icns"
  icon_path="$RESOURCES_DIR/$icon_name"
  if [[ ! -f "$icon_path" ]]; then
    warn "Icon file $icon_path not found."
  else
    tmp_iconset="$(mktemp -d /tmp/po_iconset.XXXXXX)"
    trap 'rm -rf "$tmp_iconset"' EXIT
    if iconutil -c iconset "$icon_path" -o "$tmp_iconset" >/dev/null 2>&1; then
      if [[ -f "$tmp_iconset/icon_512x512@2x.png" ]]; then
        echo "Icon check: 1024x1024 (512x512@2x) present."
      else
        warn "Icon check: 1024x1024 (512x512@2x) size NOT found in $icon_name."
      fi
    else
      warn "Icon check: failed to extract iconset from $icon_name."
    fi
  fi
fi

# Architecture check
if [[ -x "$EXECUTABLE_PATH" ]]; then
  arch_info=$(lipo -info "$EXECUTABLE_PATH" 2>/dev/null || true)
  echo "Binary arch: $arch_info"
  if [[ "$arch_info" == *"Non-fat file"* && "$arch_info" == *"arm64"* && "$arch_info" != *"x86_64"* ]]; then
    warn "Binary is arm64-only; deliver universal (arm64 + x86_64) or keep min OS at 12.0."
  fi
else
  warn "Executable not found at $EXECUTABLE_PATH"
fi

# Installer certificate check
if security find-certificate -c "$INSTALLER_CERT" -a -Z >/dev/null 2>&1; then
  echo "Installer certificate found: $INSTALLER_CERT"
else
  warn "Installer certificate not found: $INSTALLER_CERT"
fi

echo "Building $PKG_OUTPUT ..."
productbuild \
  --component "$APP_NAME" /Applications \
  --sign "$INSTALLER_CERT" \
  --identifier com.metacortexstudio.PromptOrchestrator \
  "$PKG_OUTPUT"

echo "Created $PKG_OUTPUT"
