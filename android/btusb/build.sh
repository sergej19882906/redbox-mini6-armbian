#!/bin/bash
# Сборка btusb.ko для BSP-ядра 4.9.118 (Redbox Mini 6 / Pendoo X6 ATV 2.1.19)
#
# Результат: btusb.ko = композитный модуль btusb + btintel + btbcm + btrtl
# (vendor-хелперы вкомпилированы внутрь, т.к. в ядре CONFIG_BT_BCM/INTEL/RTL
#  не включены; отдельными .ko их ставить некуда).
#
# Проверено на ядре Pendoo: 71/71 импортируемых символа присутствуют в kallsyms,
# vermagic "4.9.118 SMP preempt mod_unload modversions aarch64" совпадает точно.
#
# Инструменты:
#   aarch64: Bootlin aarch64--glibc--stable-2024.05-1 (gcc 13.3)
#   host:    bc, flex, bison (deb-пакеты, dpkg -x в локальный каталог)
#   разбор kallsyms: pip install vmlinux-to-elf pyelftools
set -e
KSRC=${KSRC:-/tmp/mega/linux-4.9/linux-4.9.118}
TC=/tmp/mega/tc/aarch64--glibc--stable-2024.05-1/bin/aarch64-buildroot-linux-gnu-
MODDIR=$(dirname "$0")

# 1. дерево ядра: конфиг Pendoo + CONFIG_BT_HCIBTUSB=m
cd "$KSRC"
cp /tmp/mega/pd_kernel_config.txt .config
sed -i 's/^# CONFIG_BT_HCIBTUSB is not set/CONFIG_BT_HCIBTUSB=m/' .config

# 2. подготовка дерева (фикс gcc>=10 для dtc в 4.9: yylloc -> extern)
sed -i 's/^YYLTYPE yylloc;/extern YYLTYPE yylloc;/' scripts/dtc/dtc-lexer.lex.c
export PATH=/tmp/tools/sys/usr/bin:$PATH
make ARCH=arm64 CROSS_COMPILE=$TC olddefconfig
make ARCH=arm64 CROSS_COMPILE=$TC prepare
make ARCH=arm64 CROSS_COMPILE=$TC scripts          # modpost + genksyms

# 3. модуль (composite: 4 объекта в один .ko)
cd "$MODDIR"
for f in btusb.c btintel.c btbcm.c btrtl.c; do
    cp "$KSRC/drivers/bluetooth/$f" .
done
cp btusb.c btusb_core.c
make clean >/dev/null
make    # -C "$KSRC" M="$PWD" ARCH=arm64 CROSS_COMPILE=$TC modules

# 4. MODVERSIONS: kernel требует __versions с CRC из Module.symvers, а у нас
#    CRC ядра недоступны (в kallsyms BSP __crc_* отсутствуют). Модуль без
#    секции __versions ядро 4.9 загружает без CRC-проверки (check_version()
#    вернёт 1 при versindex==0), vermagic при этом совпадает точно.
${TC}objcopy -R __versions btusb_all.ko btusb.ko
sha256sum btusb.ko
