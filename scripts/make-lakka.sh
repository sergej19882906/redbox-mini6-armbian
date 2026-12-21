#!/bin/bash
# Build a Lakka image for Redbox Mini 6 (v1) from the official Tanix TX6 image:
# replaces the TX6 DTB with the Redbox Mini 6 DTB (1 GB RAM, XR819, AC200 ETH).
# Requires: mtools (apt-get install mtools)
# Usage: make-lakka.sh /path/to/Lakka-H6.aarch64-*.img.gz [output.img.gz]
set -euo pipefail

IMG_GZ="$1"
OUT="${2:-$(pwd)/redbox-mini6-lakka-$(date -u +%Y%m%d).img.gz}"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DTB="$REPO_ROOT/dtb/sun50i-h6-redbox-mini6.dtb"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

command -v mcopy >/dev/null || { echo "mtools is required (apt-get install mtools)" >&2; exit 1; }
[ -f "$DTB" ] || { echo "DTB not found: $DTB" >&2; exit 1; }

echo ">> preparing image"
case "$IMG_GZ" in
  *.gz)
    gunzip -kf "$IMG_GZ"
    IMG="${IMG_GZ%.gz}"
    ;;
  *)
    echo "   input is not .gz - using as is (already decompressed)"
    IMG="$IMG_GZ"
    ;;
esac

# first partition (FAT boot) offset
OFFSET=$(python3 - "$IMG" <<'EOF'
import struct, sys
mbr = open(sys.argv[1], "rb").read(512)
for i in range(4):
    e = mbr[446+16*i:446+16*(i+1)]
    if e[4] in (0x01, 0x04, 0x06, 0x0b, 0x0c, 0x0e):
        print(struct.unpack("<I", e[8:12])[0] * 512)
        break
EOF
)
[ -n "$OFFSET" ] || { echo "no FAT partition found in $IMG" >&2; exit 1; }

export MTOOLSRC="$WORK/mtoolsrc"
printf 'drive x: file="%s" offset=%s\n' "$IMG" "$OFFSET" > "$MTOOLSRC"

echo ">> boot partition contents (before):"
mdir -/ x:/ | sed 's/^/   /'

DTBNAME="sun50i-h6-tanix-tx6.dtb"
echo ">> injecting Redbox Mini 6 DTB as /$DTBNAME"
mcopy -n -o "$DTB" "x:/$DTBNAME"

echo ">> verify"
mcopy -n "x:/$DTBNAME" "$WORK/check.dtb"
cmp "$DTB" "$WORK/check.dtb" && echo "   DTB verified byte-for-byte"

echo ">> zeroing free FAT clusters (reclaim bytes of deleted files, keeps .gz small)"
python3 "$REPO_ROOT/scripts/zero-fat-free.py" "$IMG" "$OFFSET"

echo ">> re-packing $OUT"
gzip -6 -c "$IMG" > "$OUT"
ls -lh "$OUT"

echo ">> sha256:"
sha256sum "$OUT" | tee "${OUT}.sha256"
