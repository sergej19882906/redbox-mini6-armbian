#!/bin/bash
# Сборка xradio_wlan.ko (XR819 SDIO Wi-Fi) для Armbian-ядра 6.18.40-current-sunxi64
#
# Результат: xradio_wlan.ko — mainline-порт драйвера XR819 (fifteenhex/xradio,
# коммит 3ce657ae533e2213f6fda2297da1598fa11d7a03; именно этот коммит
# используется OpenWrt-пакетом 7noemo/xradio-openwrt и проверенно собирается
# против ядра 6.18).
#
# Проверено на ядре из Armbian-образа v1.2 (6.18.40-current-sunxi64):
#   * vermagic "6.18.40-current-sunxi64 SMP preempt mod_unload aarch64" совпадает точно
#   * 130/130 импортируемых символов разрешаются: 98 ядро, 26 mac80211.ko, 6 cfg80211.ko
#   * CONFIG_MODVERSIONS не установлен — раздел __versions не нужен
#
# Инструменты:
#   aarch64: Bootlin aarch64--glibc--stable-2024.05-1 (gcc 13.3)
#   host:    bc, flex, bison, m4 (deb-пакеты, dpkg -x в локальный каталог)
set -e
KSRC=${KSRC:-/tmp/xr/linux-6.18.40}
SRCDIR=${SRCDIR:-/tmp/xr/fifteenhex}          # клон fifteenhex/xradio @ 3ce657ae
TC=/tmp/xr/tc/aarch64--glibc--stable-2024.05-1/bin/aarch64-buildroot-linux-gnu-
TOOLSBIN=/tmp/tools/sys/usr/bin
MODDIR=$(dirname "$0")

# 1. дерево ядра: конфиг из образа Armbian + суффикс версии
cd "$KSRC"
cp "${CONF:-/tmp/xr/armbian-config}" .config
sed -i 's/^CONFIG_LOCALVERSION=""/CONFIG_LOCALVERSION="-current-sunxi64"/' .config

# 2. host-инструменты (flex/bison/m4/bc распакованы из deb, пути через env)
export PATH=$TOOLSBIN:$(dirname $TC):$PATH
export LD_LIBRARY_PATH=/tmp/tools/sys/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
export BISON_PKGDATADIR=/tmp/tools/sys/usr/share/bison
export M4=$TOOLSBIN/m4

make ARCH=arm64 CROSS_COMPILE=$TC olddefconfig
make ARCH=arm64 CROSS_COMPILE=$TC prepare
make ARCH=arm64 CROSS_COMPILE=$TC scripts
make ARCH=arm64 CROSS_COMPILE=$TC scripts/module.lds   # генерируется отдельно!

# 3. модуль
B=$(mktemp -d)
cp "$SRCDIR"/*.c "$SRCDIR"/*.h "$SRCDIR"/Makefile "$B"/
make -C "$KSRC" M="$B" ARCH=arm64 CROSS_COMPILE=$TC KBUILD_MODPOST_WARN=1 modules
# KBUILD_MODPOST_WARN=1: modpost ругается на "undefined" символы, т.к. в дереве
# нет полного Module.symvers (ядро не строилось целиком); реальное разрешение
# символов проверяется отдельно по System.map/kallsyms и экспортам mac80211/cfg80211.
cp "$B/xradio_wlan.ko" "$MODDIR/xradio_wlan.ko"
sha256sum "$MODDIR/xradio_wlan.ko" > "$MODDIR/xradio_wlan.ko.sha256"
rm -rf "$B"
echo "OK: $MODDIR/xradio_wlan.ko"
