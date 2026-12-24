#!/bin/bash
# Patch a Velvet OS (Debian trixie) allwinner_h6 image so it works on
# Redbox Mini 6 (v1, Tanix TX6 clone, 1 GB RAM, XR819 Wi-Fi):
#   1. replace the embedded u-boot with the Tanix TX6 build (proper DRAM setup)
#   2. boot partition (ext4): install the Redbox Mini 6 DTB and point
#      extlinux.conf to it, fix mem=2048M -> mem=1024M (the box has 1 GB)
#   3. build the xradio_wlan.ko module against the exact Velvet kernel
#      (config is taken from the boot partition, vermagic must match)
#   4. rootfs (btrfs): install module + XR819 firmware, run depmod
# The image is patched in place. Must run as root (losetup/mount).
# Requires: btrfs-progs e2fsprogs gcc-aarch64-linux-gnu bc flex bison
#           libssl-dev libelf-dev cpio xz-utils
# Usage: UBOOT_DD=/path/boot-tanix_tx6.dd build-velvet.sh /path/to/allwinner_h6-*.img
set -euo pipefail

IMG="$1"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
XR819_COMMIT="3ce657ae533e2213f6fda2297da1598fa11d7a03"
DTB="${DTB:-$REPO_ROOT/dtb/sun50i-h6-redbox-mini6.dtb}"
WORK=$(mktemp -d)
LOOP=""
MNT_BOOT="$WORK/boot"
MNT_ROOT="$WORK/root"
trap 'cleanup' EXIT

cleanup() {
  umount "$MNT_BOOT" 2>/dev/null || true
  umount "$MNT_ROOT" 2>/dev/null || true
  if [ -n "$LOOP" ]; then
    losetup -d "$LOOP" 2>/dev/null || true
  fi
  rm -rf "$WORK"
}

command -v losetup >/dev/null || { echo "losetup not found" >&2; exit 1; }
if ! command -v mount.btrfs >/dev/null && ! command -v btrfs >/dev/null; then
  echo "btrfs-progs missing - installing"
  apt-get update -qq && apt-get install -y -qq btrfs-progs
fi
command -v mount.btrfs >/dev/null || command -v btrfs >/dev/null \
  || { echo "btrfs-progs still missing after install attempt" >&2; exit 1; }
echo "   tools: $(command -v mount.btrfs || command -v btrfs)"
command -v aarch64-linux-gnu-gcc >/dev/null || { echo "gcc-aarch64-linux-gnu is required" >&2; exit 1; }
[ -f "$DTB" ] || { echo "DTB not found: $DTB" >&2; exit 1; }
[ "$(id -u)" = "0" ] || { echo "must run as root (losetup/mount)" >&2; exit 1; }

# ---- 1. u-boot: Tanix TX6 boot block --------------------------------------
if [ -n "${UBOOT_DD:-}" ]; then
  echo ">> writing Tanix TX6 u-boot ($UBOOT_DD) to the start of the image"
  UBSIZE=$(stat -c '%s' "$UBOOT_DD")
  [ "$UBSIZE" -lt 16777216 ] || { echo "u-boot dd too large ($UBSIZE bytes)" >&2; exit 1; }
  # the dd covers the MBR partition table area - save and restore it afterwards
  dd if="$IMG" of="$WORK/mbr-table.bak" bs=1 skip=446 count=66 status=none
  dd if="$UBOOT_DD" of="$IMG" conv=notrunc status=none
  dd if="$WORK/mbr-table.bak" of="$IMG" bs=1 seek=446 count=66 conv=notrunc status=none
  sync
else
  echo ">> UBOOT_DD not set - keeping the u-boot already in the image"
fi

# ---- 2. mount partitions ----------------------------------------------------
echo ">> attaching $IMG"
LOOP=$(losetup -fP --show "$IMG")
partprobe "$LOOP" 2>/dev/null || true
for i in $(seq 1 30); do
  [ -b "${LOOP}p1" ] && [ -b "${LOOP}p2" ] && break
  partprobe "$LOOP" 2>/dev/null || true
  sleep 1
done
[ -b "${LOOP}p1" ] && [ -b "${LOOP}p2" ] || { echo "partitions did not appear on $LOOP" >&2; exit 1; }
mkdir -p "$MNT_BOOT" "$MNT_ROOT"
mount "${LOOP}p1" "$MNT_BOOT"
mount "${LOOP}p2" "$MNT_ROOT"

KVER=$(ls -1 "$MNT_BOOT" | grep -E '^dtb-.*[0-9]' | head -1 | sed 's/^dtb-//')
[ -n "$KVER" ] || { echo "cannot detect kernel version from boot partition" >&2; exit 1; }
KBASE=$(printf '%s' "$KVER" | cut -d- -f1)
echo "   kernel: $KVER (base $KBASE)"
[ -f "$MNT_BOOT/config-$KVER" ] || { echo "no config-$KVER in boot partition" >&2; exit 1; }
[ -d "$MNT_ROOT/lib/modules/$KVER" ] || { echo "no /lib/modules/$KVER in rootfs" >&2; exit 1; }

# ---- 3. kernel tree with exact release string ------------------------------
KURL="https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-$KBASE.tar.xz"
echo ">> downloading kernel source $KURL"
mkdir -p "$WORK/ksrc"
curl -fL --retry 3 --connect-timeout 30 -o "$WORK/linux.tar.xz" "$KURL"
tar -xf "$WORK/linux.tar.xz" -C "$WORK/ksrc"
KSRC=$(find "$WORK/ksrc" -mindepth 1 -maxdepth 1 -type d | head -1)
cd "$KSRC"

cp "$MNT_BOOT/config-$KVER" .config
# the release string of the velvet kernel carries a trailing "+" (git build);
# vanilla tarball sources produce no "+" - fold it into CONFIG_LOCALVERSION
LV=$(grep '^CONFIG_LOCALVERSION=' .config | sed 's/^CONFIG_LOCALVERSION=//; s/^"\(.*\)"$/\1/')
case "$KVER" in
  *+) LV="${LV}+" ;;
esac
sed -i "s/^CONFIG_LOCALVERSION=.*/CONFIG_LOCALVERSION=\"$LV\"/" .config
sed -i 's/^CONFIG_LOCALVERSION_AUTO=.*/# CONFIG_LOCALVERSION_AUTO is not set/' .config
echo "   CONFIG_LOCALVERSION=\"$LV\" -> release $(make -s kernelrelease ARCH=arm64 2>/dev/null || true)"

echo ">> preparing kernel (olddefconfig/prepare/modules_prepare)"
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- olddefconfig
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- prepare
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- modules_prepare
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- scripts
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- scripts/module.lds

REL=$(make -s kernelrelease ARCH=arm64)
if [ "$REL" != "$KVER" ]; then
  echo "FATAL: kernel release mismatch - built '$REL' != image '$KVER'" >&2
  exit 1
fi

# ---- 4. xradio module --------------------------------------------------------
echo ">> cloning fifteenhex/xradio @ $XR819_COMMIT"
git clone -q https://github.com/fifteenhex/xradio "$WORK/xradio-src"
git -C "$WORK/xradio-src" checkout -q "$XR819_COMMIT"
B="$WORK/xradio-build"
mkdir -p "$B"
cp "$WORK/xradio-src"/*.c "$WORK/xradio-src"/*.h "$WORK/xradio-src"/Makefile "$B"/
make -C "$KSRC" M="$B" ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- KBUILD_MODPOST_WARN=1 modules
KO="$B/xradio_wlan.ko"
[ -f "$KO" ] || { echo "module build produced no xradio_wlan.ko" >&2; exit 1; }

REFMOD=$(find "$MNT_ROOT/lib/modules/$KVER" -name '*.ko' -print -quit)
[ -n "$REFMOD" ] || { echo "no reference module in rootfs" >&2; exit 1; }
REFVER=$(modinfo -F vermagic "$REFMOD")
OURS=$(modinfo -F vermagic "$KO")
echo "   reference vermagic: $REFVER"
echo "   built vermagic:     $OURS"
if [ "$OURS" != "$REFVER" ]; then
  echo "FATAL: vermagic mismatch - built '$OURS' != system '$REFVER'" >&2
  exit 1
fi
echo "   vermagic matches - OK"

# ---- 5. cedrus V4L2 hw decoder ----------------------------------------------
echo ">> enabling and building cedrus (V4L2 stateless decoder)"
# NOTE: cedrus Kconfig is only sourced when CONFIG_VIDEO_SUNXI=y
./scripts/config --enable CONFIG_VIDEO_SUNXI
./scripts/config --module CONFIG_VIDEO_SUNXI_CEDRUS
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- olddefconfig
grep -q '^CONFIG_VIDEO_SUNXI_CEDRUS=m' .config \
  || { echo "FATAL: CONFIG_VIDEO_SUNXI_CEDRUS did not stick in .config" >&2; exit 1; }
# regenerate include/config/auto.conf (obj-$(CONFIG_...) in M= reads it, not .config)
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- prepare
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- modules_prepare
make -C "$KSRC" M="drivers/staging/media/sunxi/cedrus" \
  ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- KBUILD_MODPOST_WARN=1 modules
CEDRUS_KO=$(find drivers/staging/media/sunxi/cedrus -name '*cedrus*.ko' -print -quit)
[ -n "$CEDRUS_KO" ] || { echo "cedrus build produced no .ko" >&2; exit 1; }
CEDRUS_VER=$(modinfo -F vermagic "$CEDRUS_KO")
echo "   cedrus vermagic: $CEDRUS_VER"
if [ "$CEDRUS_VER" != "$REFVER" ]; then
  echo "FATAL: cedrus vermagic mismatch - built '$CEDRUS_VER' != system '$REFVER'" >&2
  exit 1
fi
echo "   cedrus built: $CEDRUS_KO"

# ---- 6. install modules + firmware into the rootfs ---------------------------
echo ">> installing module and firmware into rootfs"
MODDIR="$MNT_ROOT/lib/modules/$KVER/kernel/drivers/net/wireless/xradio"
CEDRUS_DIR="$MNT_ROOT/lib/modules/$KVER/kernel/drivers/staging/media/sunxi/cedrus"
FIRMDIR="$MNT_ROOT/lib/firmware/xr819"
mkdir -p "$MODDIR" "$CEDRUS_DIR" "$FIRMDIR"
cp "$KO" "$MODDIR/xradio_wlan.ko"
cp "$CEDRUS_KO" "$CEDRUS_DIR/"
cp "$REPO_ROOT"/wifi/xradio/firmware/{fw,boot,sdd}_xr819.bin "$FIRMDIR"/
depmod -b "$MNT_ROOT" "$KVER"
grep -q '^alias sdio:' "$MNT_ROOT/lib/modules/$KVER/modules.alias" \
  || { echo "::warning::no sdio alias in modules.alias" >&2; }
echo "   module installed: $MODDIR/xradio_wlan.ko"
echo "   cedrus installed: $CEDRUS_DIR/$(basename "$CEDRUS_KO")"
echo "   firmware installed: $FIRMDIR/"

# ---- 7. boot partition: DTB + extlinux --------------------------------------
echo ">> installing Redbox Mini 6 DTB and patching extlinux.conf"
cp "$DTB" "$MNT_BOOT/dtb-$KVER/sun50i-h6-redbox-mini6.dtb"
CONF="$MNT_BOOT/extlinux/extlinux.conf"
[ -f "$CONF" ] || { echo "extlinux.conf not found" >&2; exit 1; }
sed -i 's|^\(\s*FDT\s\).*dtb-[^/]*/.*|\1../dtb-'"$KVER"'/sun50i-h6-redbox-mini6.dtb|' "$CONF"
sed -i 's/\bmem=2048M\b/mem=1024M/g' "$CONF"
echo "   --- extlinux.conf ---"
sed 's/^/   | /' "$CONF"
grep -q 'sun50i-h6-redbox-mini6.dtb' "$CONF" \
  || { echo "FATAL: extlinux.conf does not reference the redbox dtb" >&2; exit 1; }
grep -q 'mem=1024M' "$CONF" \
  || { echo "FATAL: extlinux.conf has no mem=1024M" >&2; exit 1; }
grep -q 'mem=2048M' "$CONF" \
  && { echo "FATAL: mem=2048M still present in extlinux.conf" >&2; exit 1; }
[ "$(sha256sum "$MNT_BOOT/dtb-$KVER/sun50i-h6-redbox-mini6.dtb" | awk '{print $1}')" \
  = "$(sha256sum "$DTB" | awk '{print $1}')" ] \
  || { echo "FATAL: dtb copy mismatch" >&2; exit 1; }

sync
echo "OK: Velvet OS image patched for Redbox Mini 6 (u-boot TX6, DTB, mem=1024M, XR819)"
