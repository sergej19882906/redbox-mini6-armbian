# USB-Ethernet (ASIX AX88179 + Realtek RTL8152) для ATV-образа

Модули `asix.ko`/`r8152.ko` собираются против BSP-ядра 4.9.118 скриптом
`build.sh` (зеркало `android/btusb/build.sh`: тот же Bootlin toolchain и
дерево ядра в `/tmp/mega/linux-4.9`).Vermagic совпадает с ядром образа.

`build_system_atv.sh` кладёт их в `/system/lib/modules` и добавляет
`/system/etc/init/usb-eth.rc` с insmod при early-init.
