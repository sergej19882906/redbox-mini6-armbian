#!/bin/bash
# Сборка asix.ko + r8152.ko для BSP-ядра 4.9.118 (ATV-образ, USB-Ethernet).
# Зеркалит android/btusb/build.sh: тот же toolchain и дерево ядра.
# Результат: asix.ko, r8152.ko рядом со скриптом — их кладёт build_system_atv.sh
# в /system/lib/modules + /system/etc/init/usb-eth.rc.
set -e
KSRC=${KSRC:-/tmp/mega/linux-4.9/linux-4.9.118}
TC=${TC:-/tmp/mega/tc/aarch64--glibc--stable-2024.05-1/bin/aarch64-buildroot-linux-gnu-}
MODDIR=$(cd "$(dirname "$0")" && pwd)

cd "$KSRC"
[ -f .config ] || cp /tmp/mega/pd_kernel_config.txt .config
sed -i -e 's/^# CONFIG_USB_NET_AX88179_178A is not set/CONFIG_USB_NET_AX88179_178A=m/' \
       -e 's/^# CONFIG_USB_NET_RNDIS_HOST is not set/CONFIG_USB_NET_RNDIS_HOST=m/' \
       -e 's/^# CONFIG_USB_RTL8152 is not set/CONFIG_USB_RTL8152=m/' .config
sed -i 's/^YYLTYPE yylloc;/extern YYLTYPE yylloc;/' scripts/dtc/dtc-lexer.lex.c 2>/dev/null || true
export PATH=/tmp/tools/sys/usr/bin:$PATH
make ARCH=arm64 CROSS_COMPILE=$TC olddefconfig
make ARCH=arm64 CROSS_COMPILE=$TC prepare
make ARCH=arm64 CROSS_COMPILE=$TC scripts

cd "$MODDIR"
for f in asix.c r8152.c; do cp "$KSRC/drivers/net/usb/$f" .; done
# зависимости asix: mii
cp "$KSRC/drivers/net/mii.c" .
sed -i 's/^obj-m += asix.o r8152.o/obj-m += asix.o r8152.o mii.o/' Kbuild
make -C "$KSRC" M="$PWD" ARCH=arm64 CROSS_COMPILE=$TC modules
ls -lh asix.ko r8152.ko
