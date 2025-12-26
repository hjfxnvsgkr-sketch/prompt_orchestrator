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
APP_CERT="${APP_CERT:-3rd Party Mac Developer Application: Umut Gulsen (B2ACRK58QR)}"
INSTALLER_CERT="${INSTALLER_CERT:-3rd Party Mac Developer Installer: Umut Gulsen (B2ACRK58QR)}"
ENTITLEMENTS="${ENTITLEMENTS:-$(dirname "$0")/entitlements.plist}"
HELPER_ENTITLEMENTS="${HELPER_ENTITLEMENTS:-$(dirname "$0")/entitlements_helper.plist}"
PROVISION_PROFILE="${PROVISION_PROFILE:-${MAS_PROVISION_PROFILE:-}}"
APPICON_BASE="$(dirname "$0")/assets/AppIcon1024.png"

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
ensure_key "CFBundleIconName" "AppIcon"

if [[ ${#modified[@]} -gt 0 ]]; then
  echo "Plist changes:"
  for m in "${modified[@]}"; do
    echo "  - $m"
  done
else
  echo "Plist changes: none needed."
fi

# Ensure entitlements exist for sandboxing.
if [[ ! -f "$ENTITLEMENTS" ]]; then
  echo "ERROR: Entitlements file not found at $ENTITLEMENTS" >&2
  exit 1
fi
if ! /usr/libexec/PlistBuddy -c "Print :com.apple.security.app-sandbox" "$ENTITLEMENTS" >/dev/null 2>&1; then
  echo "ERROR: com.apple.security.app-sandbox missing in $ENTITLEMENTS" >&2
  exit 1
fi
if [[ ! -f "$HELPER_ENTITLEMENTS" ]]; then
  echo "ERROR: Helper entitlements file not found at $HELPER_ENTITLEMENTS" >&2
  exit 1
fi
if ! /usr/libexec/PlistBuddy -c "Print :com.apple.security.app-sandbox" "$HELPER_ENTITLEMENTS" >/dev/null 2>&1; then
  echo "ERROR: com.apple.security.app-sandbox missing in $HELPER_ENTITLEMENTS" >&2
  exit 1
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
    tmp_iconset="$(mktemp -d /tmp/po_iconset.XXXXXX.iconset)"
    if iconutil -c iconset "$icon_path" -o "$tmp_iconset" >/dev/null 2>&1; then
      if [[ -f "$tmp_iconset/icon_512x512@2x.png" ]]; then
        echo "Icon check: 1024x1024 (512x512@2x) present."
      else
        warn "Icon check: 1024x1024 (512x512@2x) size NOT found in $icon_name."
      fi
    else
      warn "Icon check: failed to extract iconset from $icon_name."
    fi
    rm -rf "$tmp_iconset"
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

# App certificate check
if security find-certificate -c "$APP_CERT" -a -Z >/dev/null 2>&1; then
  echo "App certificate found: $APP_CERT"
else
  warn "App certificate not found: $APP_CERT"
fi

# Sign nested binaries first (no entitlements), then sign app with entitlements.
# Build an asset catalog into Assets.car to satisfy App Store checks.
if [[ -f "$APPICON_BASE" ]]; then
  tmp_assets="$(mktemp -d /tmp/po_assets.XXXXXX)"
  iconset="$tmp_assets/AppIcon.xcassets/AppIcon.appiconset"
  mkdir -p "$iconset"
  cp "$APPICON_BASE" "$iconset"/icon_1024x1024.png
  for size in 16 32 64 128 256 512; do
    sips -z $size $size "$APPICON_BASE" --out "$iconset/icon_${size}x${size}.png" >/dev/null
    double=$((size*2))
    sips -z $double $double "$APPICON_BASE" --out "$iconset/icon_${size}x${size}@2x.png" >/dev/null
  done
  cat >"$iconset/Contents.json" <<'JSON'
{
  "images": [
    {"filename": "icon_16x16.png", "size": "16x16", "scale": "1x", "idiom": "mac"},
    {"filename": "icon_16x16@2x.png", "size": "16x16", "scale": "2x", "idiom": "mac"},
    {"filename": "icon_32x32.png", "size": "32x32", "scale": "1x", "idiom": "mac"},
    {"filename": "icon_32x32@2x.png", "size": "32x32", "scale": "2x", "idiom": "mac"},
    {"filename": "icon_128x128.png", "size": "128x128", "scale": "1x", "idiom": "mac"},
    {"filename": "icon_128x128@2x.png", "size": "128x128", "scale": "2x", "idiom": "mac"},
    {"filename": "icon_256x256.png", "size": "256x256", "scale": "1x", "idiom": "mac"},
    {"filename": "icon_256x256@2x.png", "size": "256x256", "scale": "2x", "idiom": "mac"},
    {"filename": "icon_512x512.png", "size": "512x512", "scale": "1x", "idiom": "mac"},
    {"filename": "icon_512x512@2x.png", "size": "512x512", "scale": "2x", "idiom": "mac"}
  ],
  "info": {"version": 1, "author": "xcode"}
}
JSON
  xcrun actool \
    --compile "$RESOURCES_DIR" \
    --platform macosx \
    --app-icon AppIcon \
    --minimum-deployment-target 12.0 \
    --output-partial-info-plist "$tmp_assets/asset_info.plist" \
    "$tmp_assets/AppIcon.xcassets" >/tmp/po_actool.log 2>&1 || warn "actool warnings; see /tmp/po_actool.log"
  rm -rf "$tmp_assets"
else
  warn "Base icon not found at $APPICON_BASE; Assets.car not regenerated."
fi

if [[ ! -f "$RESOURCES_DIR/Assets.car" ]]; then
  echo "ERROR: Assets.car not found after actool. Aborting packaging." >&2
  exit 1
fi

# Resolve provisioning profile from env or keychain directories.
resolve_profile() {
  local explicit="$1"
  if [[ -n "$explicit" && -f "$explicit" ]]; then
    echo "$explicit"
    return
  fi
  local candidate=""
  while IFS= read -r profile; do
    [[ -f "$profile" ]] || continue
    tmp_plist="$(mktemp /tmp/po_profile.XXXXXX)"
    security cms -D -i "$profile" >"$tmp_plist" 2>/dev/null || { rm -f "$tmp_plist"; continue; }
    app_id=$(/usr/libexec/PlistBuddy -c 'Print :Entitlements:com.apple.application-identifier' "$tmp_plist" 2>/dev/null || true)
    [[ -z "$app_id" ]] && app_id=$(/usr/libexec/PlistBuddy -c 'Print :Entitlements:application-identifier' "$tmp_plist" 2>/dev/null || true)
    bundle_id=${app_id#*.}
    if [[ "$bundle_id" == "com.metacortexstudio.PromptOrchestrator" ]]; then
      candidate="$profile"
      rm -f "$tmp_plist"
      break
    fi
    rm -f "$tmp_plist"
  done < <(find "$HOME/Library/MobileDevice/Provisioning Profiles" "$HOME/Downloads" -maxdepth 1 -name "*.provisionprofile" 2>/dev/null || true)
  [[ -n "$candidate" ]] && echo "$candidate"
}

resolved_profile="$(resolve_profile "$PROVISION_PROFILE")"
if [[ -n "$resolved_profile" ]]; then
  PROVISION_PROFILE="$resolved_profile"
  echo "Using provisioning profile: $PROVISION_PROFILE"
else
  warn "No matching Mac App Store provisioning profile found for com.metacortexstudio.PromptOrchestrator. Please create/download one in Apple Developer (Mac App Store, App ID: com.metacortexstudio.PromptOrchestrator) and retry."
fi

# Optional: embed provisioning profile if provided (required for TestFlight).
if [[ -n "$PROVISION_PROFILE" && -f "$PROVISION_PROFILE" ]]; then
  echo "Embedding provisioning profile: $PROVISION_PROFILE"
  cp "$PROVISION_PROFILE" "$APP_NAME/Contents/embedded.provisionprofile"
fi

# Ensure the signed app includes application/team identifiers from the profile (TestFlight requirement).
ENTITLEMENTS_TO_USE="$ENTITLEMENTS"
if [[ -n "$PROVISION_PROFILE" && -f "$PROVISION_PROFILE" ]]; then
  profile_plist="$(mktemp /tmp/po_profile.XXXXXX)"
  if security cms -D -i "$PROVISION_PROFILE" >"$profile_plist" 2>/dev/null; then
    profile_app_id=$(/usr/libexec/PlistBuddy -c 'Print :Entitlements:application-identifier' "$profile_plist" 2>/dev/null || true)
    [[ -z "$profile_app_id" ]] && profile_app_id=$(/usr/libexec/PlistBuddy -c 'Print :Entitlements:com.apple.application-identifier' "$profile_plist" 2>/dev/null || true)
    profile_team_id=$(/usr/libexec/PlistBuddy -c 'Print :Entitlements:com.apple.developer.team-identifier' "$profile_plist" 2>/dev/null || true)
    if [[ -z "$profile_team_id" && -n "$profile_app_id" ]]; then
      profile_team_id="${profile_app_id%%.*}"
    fi
    if [[ -n "$profile_app_id" || -n "$profile_team_id" ]]; then
      tmp_entitlements="$(mktemp -t po_entitlements)"
      cp "$ENTITLEMENTS" "$tmp_entitlements"
      if [[ -n "$profile_app_id" ]]; then
        /usr/libexec/PlistBuddy -c "Add :com.apple.application-identifier string $profile_app_id" "$tmp_entitlements" 2>/dev/null \
          || /usr/libexec/PlistBuddy -c "Set :com.apple.application-identifier $profile_app_id" "$tmp_entitlements"
      fi
      if [[ -n "$profile_team_id" ]]; then
        /usr/libexec/PlistBuddy -c "Add :com.apple.developer.team-identifier string $profile_team_id" "$tmp_entitlements" 2>/dev/null \
          || /usr/libexec/PlistBuddy -c "Set :com.apple.developer.team-identifier $profile_team_id" "$tmp_entitlements"
      fi
      ENTITLEMENTS_TO_USE="$tmp_entitlements"
      echo "Entitlements updated with application/team identifier from provisioning profile."
    fi
  else
    warn "Unable to parse provisioning profile entitlements."
  fi
  rm -f "$profile_plist"
fi

# Remove quarantine attributes to satisfy MAS/TestFlight checks (including embedded profile).
echo "Clearing quarantine/xattr flags..."
xattr -cr "$APP_NAME" || true
if [[ -f "$APP_NAME/Contents/embedded.provisionprofile" ]]; then
  xattr -d com.apple.quarantine "$APP_NAME/Contents/embedded.provisionprofile" 2>/dev/null || true
fi

echo "Signing nested executables and dylibs..."
STOREKIT_HELPER_RESOURCES="$APP_NAME/Contents/Resources/desktop/storekit_entitlements"
STOREKIT_HELPER_FRAMEWORKS="$APP_NAME/Contents/Frameworks/desktop/storekit_entitlements"
if [[ ! -f "$STOREKIT_HELPER_RESOURCES" && ! -f "$STOREKIT_HELPER_FRAMEWORKS" ]]; then
  warn "StoreKit helper not found in app bundle; skipping helper entitlements signing."
fi
find "$APP_NAME/Contents" -type f \( -perm +111 -o -name "*.dylib" -o -name "*.so" \) | while read -r bin; do
  # Only sign Mach-O files.
  if file "$bin" | grep -q "Mach-O"; then
    if [[ "$bin" == "$STOREKIT_HELPER_RESOURCES" || "$bin" == "$STOREKIT_HELPER_FRAMEWORKS" ]]; then
      # Helper must be sandboxed but must NOT carry the app identifier (no embedded profile).
      codesign --force --timestamp --options runtime --entitlements "$HELPER_ENTITLEMENTS" --sign "$APP_CERT" "$bin"
    else
      codesign --force --timestamp --options runtime --sign "$APP_CERT" "$bin"
    fi
  fi
done

echo "Signing app with sandbox entitlements..."
codesign --force --timestamp --options runtime --entitlements "$ENTITLEMENTS_TO_USE" --sign "$APP_CERT" "$APP_NAME"
codesign --verify --deep --strict --verbose=2 "$APP_NAME"
if [[ "$ENTITLEMENTS_TO_USE" != "$ENTITLEMENTS" && -f "$ENTITLEMENTS_TO_USE" ]]; then
  rm -f "$ENTITLEMENTS_TO_USE"
fi

echo "Building $PKG_OUTPUT ..."
productbuild \
  --component "$APP_NAME" /Applications \
  --sign "$INSTALLER_CERT" \
  --identifier com.metacortexstudio.PromptOrchestrator \
  "$PKG_OUTPUT"

echo "Created $PKG_OUTPUT"
