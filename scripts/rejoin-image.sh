#!/usr/bin/env bash
# Rejoin a chunked image (uploaded as .img.xz.part-NN files) into the original .img.xz
# and verify its sha256.
#
# Usage:
#   ./scripts/rejoin-image.sh <image.img.xz>          # parts are <image.img.xz>.part-NN in the same dir
#
# Example (after downloading all parts from the release):
#   gh release download v1.4 --pattern 'redbox-mini6-lxqt-*.img.xz*'
#   ./scripts/rejoin-image.sh redbox-mini6-lxqt-20261208.img.xz
#   xz -d redbox-mini6-lxqt-20261208.img.xz
set -euo pipefail

img="${1:?usage: rejoin-image.sh <image.img.xz>}"
parts=( "${img}".part-* )

if [ ! -e "${parts[0]}" ]; then
  echo "error: no parts found for $img (expected ${img}.part-00 ...)" >&2
  exit 1
fi

echo "rejoining ${#parts[@]} parts -> $img"
: > "$img"
for p in "${parts[@]}"; do
  echo "  + $(basename "$p") ($(du -h "$p" | cut -f1))"
  cat "$p" >> "$img"
done

if [ -f "${img%.*}.sha256" ] || [ -f "$(dirname "$img")/redbox-mini6-${img%%-*}.sha256" ]; then
  :
fi
# try verification against any *.sha256 that mentions this file
sh=$(grep -l "$(basename "$img")" "$(dirname "$img")"/*.sha256 2>/dev/null | head -1 || true)
if [ -n "${sh:-}" ]; then
  ( cd "$(dirname "$img")" && sha256sum -c "$(basename "$sh")" )
  echo "sha256 verified OK"
else
  echo "note: no .sha256 found next to the image - verify manually:"
  sha256sum "$img"
fi
echo "done: $img"
