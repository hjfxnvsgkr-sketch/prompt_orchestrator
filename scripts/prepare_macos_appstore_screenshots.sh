#!/usr/bin/env bash
set -euo pipefail

RAW_DIR="${1:?raw dir missing}"
OUT_DIR="${2:?out dir missing}"
TARGET_W="${3:-2880}"
TARGET_H="${4:-1800}"
ZIP_OUTPUT="${5:-0}"

mkdir -p "$OUT_DIR"

shopt -s nullglob
files=( "$RAW_DIR"/*.png "$RAW_DIR"/*.PNG "$RAW_DIR"/*.jpg "$RAW_DIR"/*.JPG "$RAW_DIR"/*.jpeg "$RAW_DIR"/*.JPEG )

if (( ${#files[@]} == 0 )); then
  echo "ERROR: No PNG/JPG screenshots found in: $RAW_DIR"
  echo "Next: Drag your screenshots into that folder, then re-run:"
  echo "  bash \"$0\" \"$RAW_DIR\" \"$OUT_DIR\" $TARGET_W $TARGET_H"
  exit 2
fi

# Natural sort for predictable ordering
IFS=$'\n' files=( $(printf "%s\n" "${files[@]}" | sort -V) ); unset IFS

i=1
for f in "${files[@]}"; do
  out="$(printf "%s/macos_%02d.png" "$OUT_DIR" "$i")"
  tmp="$(mktemp -t po_shot).png"

  # Convert input to PNG (so pipeline is consistent)
  sips -s format png "$f" --out "$tmp" >/dev/null

  w="$(sips -g pixelWidth "$tmp"  | awk '/pixelWidth/ {print $2}')"
  h="$(sips -g pixelHeight "$tmp" | awk '/pixelHeight/ {print $2}')"

  # Compute centered 16:10 crop (target ratio = 1.6)
  read crop_w crop_h < <(awk -v w="$w" -v h="$h" 'BEGIN{
    target=1.6; cur=w/h;
    if (cur>target) { cw=int(h*target); ch=h; }
    else { cw=w; ch=int(w/target); }
    if(cw<1) cw=1; if(ch<1) ch=1;
    printf "%d %d\n", cw, ch;
  }')

  # Center crop + exact resample
  sips --cropToHeightWidth "$crop_h" "$crop_w" "$tmp" --out "$tmp" >/dev/null
  sips --resampleHeightWidth "$TARGET_H" "$TARGET_W" "$tmp" --out "$out" >/dev/null

  rm -f "$tmp"
  i=$((i+1))
done

echo "OK: Screenshots ready in: $OUT_DIR"
if [[ "$ZIP_OUTPUT" == "1" ]]; then
  # Optional zip bundle
  zipfile="$OUT_DIR/macos_screenshots_${TARGET_W}x${TARGET_H}.zip"
  rm -f "$zipfile"
  (cd "$OUT_DIR" && zip -rq "$(basename "$zipfile")" ./*.png)
  echo "Zip ready for upload: $zipfile"
else
  echo "Zip skipped (pass 1 as the 5th arg to enable)."
fi
ls -lh "$OUT_DIR" | sed -n '1,60p'
