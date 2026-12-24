#!/bin/bash
# Patch a LibreELEC image so XR819 Wi-Fi works on Redbox Mini 6 (v1):
#   1. extract SYSTEM (squashfs) and KERNEL from the boot FAT partition
#   2. recover the exact kernel config from CONFIG_IKCONFIG embedded in KERNEL
#   3. build the xradio_wlan.ko module against the exact LE kernel version
#   4. install module + XR819 firmware into the rootfs, run depmod
#   5. repack SYSTEM (same compression), replace it in the boot FAT,
#      update /SYSTEM.MD5 and zero stale free-cluster bytes
# The image is patched in place.
# Requires: mtools squashfs-tools gcc-aarch64-linux-gnu bc flex bison libssl-dev libelf-dev cpio
# Usage: build-le-wifi.sh /path/to/libreelec-*.img
set -euo pipefail

IMG="$1"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
XR819_COMMIT="3ce657ae533e2213f6fda2297da1598fa11d7a03"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

command -v mcopy >/dev/null || { echo "mtools is required" >&2; exit 1; }
command -v unsquashfs >/dev/null || { echo "squashfs-tools is required" >&2; exit 1; }
command -v aarch64-linux-gnu-gcc >/dev/null || { echo "gcc-aarch64-linux-gnu is required" >&2; exit 1; }

# ---- boot FAT partition ----------------------------------------------------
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

# ---- 1. extract SYSTEM and KERNEL -----------------------------------------
echo ">> extracting SYSTEM and KERNEL from boot FAT"
mcopy -n "x:/SYSTEM" "$WORK/SYSTEM"
mcopy -n "x:/KERNEL" "$WORK/KERNEL"

echo ">> SYSTEM superblock info:"
unsquashfs -s "$WORK/SYSTEM" | sed 's/^/   /'
COMP=$(unsquashfs -s "$WORK/SYSTEM" | awk '/[Cc]ompression/{print $NF}' | head -1)
BSIZE=$(unsquashfs -s "$WORK/SYSTEM" | awk '/[Bb]lock size/{print $NF}' | head -1)
CLEVEL=$(unsquashfs -s "$WORK/SYSTEM" | awk '/compression-level/{print $NF}' | head -1)
echo "   SYSTEM squashfs: compression=$COMP block_size=$BSIZE level=$CLEVEL"
[ -n "$COMP" ] || { echo "cannot detect squashfs compression" >&2; exit 1; }
unsquashfs -n -d "$WORK/sys" "$WORK/SYSTEM" | tail -2

# LibreELEC/Lakka keep kernel modules inside the kernel-overlays tree
MODBASE=$(find "$WORK/sys/usr" -type f \( -name modules.dep -o -name modules.order \) \
           -printf '%h\n' -quit)
[ -n "$MODBASE" ] || { echo "cannot locate kernel modules in SYSTEM" >&2; exit 1; }
echo "   modules dir: ${MODBASE#"$WORK/sys"}"
KVER=$(basename "$MODBASE")
echo "   kernel version in SYSTEM: $KVER"
LIBDIR=$(dirname "$(dirname "$MODBASE")")
DEPBASE=$(dirname "$LIBDIR")

REFMOD=$(find "$MODBASE" -name '*.ko' -print -quit)
[ -n "$REFMOD" ] || { echo "no reference module found in SYSTEM" >&2; exit 1; }
REFVER=$(modinfo -F vermagic "$REFMOD")
echo "   reference vermagic: $REFVER"

# ---- 2. kernel config from IKCONFIG ---------------------------------------
echo ">> extracting kernel config from IKCONFIG in KERNEL"
python3 - "$WORK/KERNEL" "$WORK/kernel-config" <<'EOF'
import sys, zlib
data = open(sys.argv[1], "rb").read()
i = data.find(b"IKCFG_ST")
if i < 0:
    sys.exit("KERNEL has no embedded config (CONFIG_IKCONFIG is off)")
start = i + len(b"IKCFG_ST")
d = zlib.decompressobj(16 + zlib.MAX_WBITS)
cfg = d.decompress(data[start:]).decode(errors="replace")
open(sys.argv[2], "w").write(cfg)
print("config lines:", cfg.count("\n"))
EOF
[ -s "$WORK/kernel-config" ] || { echo "IKCONFIG extraction failed" >&2; exit 1; }

# ---- 3. kernel tree --------------------------------------------------------
KBASE="${KVER%%-*}"
KURL="https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-$KBASE.tar.xz"
[ "$(printf '%s' "$KBASE" | cut -d. -f1)" = "7" ] && \
  KURL="https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-$KBASE.tar.xz"
echo ">> downloading kernel source $KURL"
mkdir -p "$WORK/ksrc"
curl -fL --retry 3 --connect-timeout 30 -o "$WORK/linux.tar.xz" "$KURL"
tar -xf "$WORK/linux.tar.xz" -C "$WORK/ksrc"
KSRC=$(find "$WORK/ksrc" -mindepth 1 -maxdepth 1 -type d | head -1)
cd "$KSRC"

cp "$WORK/kernel-config" .config
# make the kernel release match $KVER exactly
sed -i 's/^CONFIG_LOCALVERSION=.*/CONFIG_LOCALVERSION=""/' .config
sed -i 's/^CONFIG_LOCALVERSION_AUTO=.*/# CONFIG_LOCALVERSION_AUTO is not set/' .config
if [ "$KVER" != "$KBASE" ]; then
  echo "CONFIG_LOCALVERSION=\"${KVER#"$KBASE"}\"" >> .config
fi

echo ">> preparing kernel (olddefconfig/prepare/modules_prepare)"
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- olddefconfig
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- prepare
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- modules_prepare
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- scripts
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- scripts/module.lds

# ---- 4. xradio module ------------------------------------------------------
echo ">> cloning fifteenhex/xradio @ $XR819_COMMIT"
git clone -q https://github.com/fifteenhex/xradio "$WORK/xradio-src"
git -C "$WORK/xradio-src" checkout -q "$XR819_COMMIT"
B="$WORK/xradio-build"
mkdir -p "$B"
cp "$WORK/xradio-src"/*.c "$WORK/xradio-src"/*.h "$WORK/xradio-src"/Makefile "$B"/
make -C "$KSRC" M="$B" ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- KBUILD_MODPOST_WARN=1 modules
KO="$B/xradio_wlan.ko"
[ -f "$KO" ] || { echo "module build produced no xradio_wlan.ko" >&2; exit 1; }

OURS=$(modinfo -F vermagic "$KO")
echo "   built vermagic:     $OURS"
if [ "$OURS" != "$REFVER" ]; then
  echo "FATAL: vermagic mismatch - built '$OURS' != system '$REFVER'" >&2
  exit 1
fi
echo "   vermagic matches - OK"

# ---- 5. install module + firmware -----------------------------------------
MODDIR="$MODBASE/kernel/drivers/net/wireless/xradio"
FIRMDIR="$LIBDIR/firmware/xr819"
mkdir -p "$MODDIR" "$FIRMDIR"
cp "$KO" "$MODDIR/xradio_wlan.ko"
cp "$REPO_ROOT"/wifi/xradio/firmware/{fw,boot,sdd}_xr819.bin "$FIRMDIR"/
depmod -b "$DEPBASE" "$KVER"
if grep -q '^alias sdio:' "$MODBASE/modules.alias"; then
  echo "   sdio alias present in modules.alias"
else
  echo "WARNING: no sdio alias in modules.alias" >&2
fi

# ---- 6. repack SYSTEM and patch the image ----------------------------------
echo ">> repacking SYSTEM ($COMP, block $BSIZE, level ${CLEVEL:-default})"
mksquashfs "$WORK/sys" "$WORK/SYSTEM.new" -comp "$COMP" -b "$BSIZE" \
  ${CLEVEL:+-Xcompression-level "$CLEVEL"} \
  -noappend -all-root -no-xattrs -info > /dev/null
NEWMD5=$(md5sum "$WORK/SYSTEM.new" | awk '{print $1}')
echo "   new SYSTEM: $(stat -c '%s' "$WORK/SYSTEM.new") bytes, md5 $NEWMD5"

echo ">> replacing SYSTEM and SYSTEM.MD5 in boot FAT"
mdel "x:/SYSTEM"         2>/dev/null || true
mdel "x:/SYSTEM.MD5"     2>/dev/null || true
mcopy -n "$WORK/SYSTEM.new" x:/SYSTEM
printf '%s  target/SYSTEM\n' "$NEWMD5" > "$WORK/SYSTEM.MD5"
mcopy -n "$WORK/SYSTEM.MD5" x:/SYSTEM.MD5

echo ">> zeroing stale free-cluster bytes"
python3 "$REPO_ROOT/scripts/zero-fat-free.py" "$IMG" "$OFFSET"

echo ">> verify"
mcopy -n "x:/SYSTEM.MD5" "$WORK/check.md5"
grep -q "$NEWMD5" "$WORK/check.md5" \
  || { echo "::error::SYSTEM.MD5 on image does not contain the new md5 - aborting, image would be corrupt"; exit 1; }
echo "   SYSTEM.MD5 verified on image"
mcopy -n "x:/SYSTEM" "$WORK/check.system"
cmp "$WORK/SYSTEM.new" "$WORK/check.system" \
  || { echo "::error::SYSTEM on image differs from the freshly built one - aborting, image would be corrupt"; exit 1; }
echo "   SYSTEM verified byte-for-byte"
echo "OK: XR819 module + firmware are inside the image"

