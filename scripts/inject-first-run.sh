#!/bin/bash
# Inject first-run automation (zram, CEC re-init, IR map) into a built Armbian .img
# Usage: sudo inject-first-run.sh /path/to/image.img
set -euo pipefail

IMG="$1"
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$REPO_ROOT/scripts/post-install"
ROOT=$(mktemp -d)
LOOP=""
CLEANED=0

cleanup() {
    [ "$CLEANED" -eq 1 ] && return 0
    umount "$ROOT" 2>/dev/null || true
    if [ -n "$LOOP" ]; then
        losetup -d "$LOOP" 2>/dev/null || true
    fi
    return 0
}
trap cleanup EXIT

mount_root() {
    if LOOP=$(losetup -fP --show "$IMG" 2>/dev/null); then
        for i in $(seq 1 30); do
            [ -b "${LOOP}p1" ] || [ -b "${LOOP}p2" ] && break
            partprobe "$LOOP" 2>/dev/null || true
            sleep 1
        done
        # rootfs: раздел с /etc/os-release (Armbian: p1 или p2)
        for part in 1 2 3 4; do
            DEV="${LOOP}p${part}"
            [ -b "$DEV" ] || continue
            if mount "$DEV" "$ROOT" 2>/dev/null; then
                if [ -f "$ROOT/etc/os-release" ]; then
                    echo "rootfs mounted from $DEV"
                    return 0
                fi
                umount "$ROOT" 2>/dev/null || true
            fi
        done
        losetup -d "$LOOP"
        LOOP=""
    fi
    START=$(sfdisk -d "$IMG" 2>/dev/null | grep -m1 'start=' | grep -o 'start= *[0-9]*' | tr -dc '0-9')
    [ -n "$START" ] || { echo "cannot find rootfs partition in $IMG" >&2; return 1; }
    mount -o offset=$((START * 512)) "$IMG" "$ROOT"
    [ -f "$ROOT/etc/os-release" ] || { echo "offset mount landed on non-rootfs" >&2; return 1; }
    echo "rootfs mounted via offset $START"
}

mount_root

install -m 0755 "$SRC/redbox-first-run.sh"     "$ROOT/usr/local/sbin/redbox-first-run.sh"
install -m 0755 "$SRC/redbox-cec-reinit.sh"    "$ROOT/usr/local/sbin/redbox-cec-reinit.sh"
install -m 0644 "$SRC/redbox-first-run.service" "$ROOT/etc/systemd/system/redbox-first-run.service"
install -m 0644 "$SRC/99-redbox-cec.rules"     "$ROOT/etc/udev/rules.d/99-redbox-cec.rules"

mkdir -p "$ROOT/etc/systemd/system/multi-user.target.wants"
ln -sf /etc/systemd/system/redbox-first-run.service \
    "$ROOT/etc/systemd/system/multi-user.target.wants/redbox-first-run.service"

CLEANED=1
umount "$ROOT"
if [ -n "$LOOP" ]; then
    losetup -d "$LOOP" || true
fi
trap - EXIT
echo "first-run automation injected into $IMG"
