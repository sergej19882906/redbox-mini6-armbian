#!/bin/bash
# ATV 1.3: применяет изменения к распакованным raw-образам system/vendor
# (после sp2raw.py) и перепаковывает их обратно в sparse .fex.
#
# Использование:
#   bash build_system_atv.sh <system_raw.img> <vendor_raw.img> <staging_dir> <out_dir>
#
# Делает:
#  1. ставит APK из staging (fetch_components.sh) по манифесту atv_components.env;
#  2. добавляет IR-раскладки из android/keylayouts-extra/ в /system/usr/keylayout/;
#  3. деблот: удаляет пакеты из debloot.list (app + priv-app + product);
#  4. приватность: дописывает privacy.prop в /system/build.prop;
#  5. USB-Ethernet: кладёт r8152.ko/asix.ko (если собраны) в /system/lib/modules
#     + usb-eth.rc в /system/etc/init/;
#  6. чистка размера: удаляет крупные неиспользуемые файлы (cleanup.list);
#  7. перепаковка raw -> sparse через sparse_enc.py.
#
# Зависимости: debugfs (e2fsprogs), python3 (sp2raw/sparse_enc из этого каталога).
set -euo pipefail
DIR=$(cd "$(dirname "$0")" && pwd)
SYS=${1:?system_raw.img}
VEN=${2:?vendor_raw.img}
STAGE=${3:?staging_dir}
OUT=${4:?out_dir}
EXTRA_KL="$DIR/../keylayouts-extra"
USBETH="$DIR/../usb-eth"
mkdir -p "$OUT"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mount_img() { # mount_img <img> <mnt>
  mkdir -p "$2"
  sudo debugfs -w -R "true" "$1" >/dev/null 2>&1 || true
  sudo mount -o loop,rw "$1" "$2"
}
umount_img() { sudo umount "$1"; }

for img in "$SYS" "$VEN"; do sudo debugfs -R "stats" "$img" >/dev/null 2>&1 || { echo "not an ext image: $img" >&2; exit 1; }; done

# ---------- system ----------
m=$tmp/sys; mount_img "$SYS" "$m"

# 1. APK из манифеста
while IFS='|' read -r name repo pattern dest note; do
  case "$name" in ''|\#*) continue;; esac
  apk="$STAGE/${name}.apk"
  [ -f "$apk" ] || { echo "нет $apk — пропуск $name" >&2; continue; }
  pkg=$(basename "$dest")
  sudo mkdir -p "$m$dest/$pkg"
  sudo cp "$apk" "$m$dest/$pkg/$pkg.apk"
  sudo chown -R 1000:1000 "$m$dest/$pkg" 2>/dev/null || true
  echo "+ APK $name -> $dest/$pkg"
done < "$DIR/atv_components.env"

# 2. дополнительные IR-раскладки
if [ -d "$EXTRA_KL" ]; then
  sudo mkdir -p "$m/system/usr/keylayout"
  for kl in "$EXTRA_KL"/*.kl; do
    [ -e "$kl" ] || continue
    sudo cp "$kl" "$m/system/usr/keylayout/"
    echo "+ keylayout $(basename "$kl")"
  done
fi

# 3. деблот
while read -r pkg; do
  case "$pkg" in ''|\#*) continue;; esac
  for base in /system/app /system/priv-app /system/product /system/product_services; do
    [ -d "$m$base/$pkg" ] && { sudo rm -rf "$m$base/$pkg"; echo "- debloat $base/$pkg"; }
  done
done < "$DIR/debloot.list"

# 4. privacy-props в build.prop
if [ -f "$DIR/privacy.prop" ]; then
  sudo tee -a "$m/system/build.prop" < "$DIR/privacy.prop" >/dev/null
  echo "+ privacy.prop -> /system/build.prop"
fi
# версия образа ATV
sudo tee -a "$m/system/build.prop" >/dev/null <<'PROP'
ro.redbox.atv.version=1.3
ro.redbox.build.date=$(date -u +%Y%m%d)
PROP
echo "+ ATV version 1.3 -> /system/build.prop"

# 5. USB-Ethernet модули
if [ -d "$USBETH" ]; then
  sudo mkdir -p "$m/system/lib/modules" "$m/system/etc/init"
  for ko in r8152.ko asix.ko; do
    [ -f "$USBETH/$ko" ] && { sudo cp "$USBETH/$ko" "$m/system/lib/modules/"; echo "+ module $ko"; }
  done
  if ls "$m/system/lib/modules/"*.ko >/dev/null 2>&1; then
    sudo tee "$m/system/etc/init/usb-eth.rc" >/dev/null <<'RC'
on early-init
    insmod /system/lib/modules/asix.ko
    insmod /system/lib/modules/r8152.ko
RC
    echo "+ usb-eth.rc"
  fi
fi

# 6. чистка размера
while read -r p; do
  case "$p" in ''|\#*) continue;; esac
  sudo rm -rf "$m/system/$p" 2>/dev/null && echo "- cleanup system/$p"
done < "$DIR/cleanup.list"

sync; umount_img "$m"

# ---------- vendor (только bt как в 1.2; без изменений) ----------
cp "$VEN" "$OUT/vendor_new_lc.fex.raw"  # заглушка: vendor перепакуем ниже

# ---------- перепаковка raw -> sparse ----------
cd "$DIR"
python3 sp2raw.py >/dev/null 2>&1 || true  # noop-страховка
python3 sparse_enc.py "$SYS" "$OUT/system_new_lc.fex"
echo "OK: $OUT/system_new_lc.fex ($(du -h "$OUT/system_new_lc.fex" | cut -f1))"
