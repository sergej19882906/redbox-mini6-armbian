# btusb.ko — USB Bluetooth для Android-сборки (ядро Pendoo 4.9.118)

## Что это

`btusb.ko` — драйвер HCI USB для BSP-ядра 4.9.118 (ATV_PendooX6_2.1.19), в котором
`CONFIG_BT_HCIBTUSB` **не включён**. Без него USB Bluetooth-свистки не работают.

Собран как **композитный модуль**: btusb + btintel + btbcm + btrtl в одном .ko,
потому что в ядре нет `CONFIG_BT_BCM/INTEL/RTL` и подкладывать их некуда.
Intel/Broadcom/Realtek-свистки получают firmware-loading пути, CSR и прочие
генерик-донглы работают как чистый HCI USB.

## Готовый артефакт

| | |
|---|---|
| Файл | `btusb.ko` (98 352 B) |
| SHA-256 | `682a8f4d780e71e81e1ee1963920131cdf43272ef67c2d7610beca77140f07fd` |
| vermagic | `4.9.118 SMP preempt mod_unload modversions aarch64` — точное совпадение |
| Импорты | 71 символ, все проверены по kallsyms ядра Pendoo (vmlinux-to-elf) |
| MODVERSIONS | секция `__versions` удалена (`objcopy -R`); ядро 4.9 при её
отсутствии (`versindex == 0`) пропускает CRC-проверку символов —
`check_version()` возвращает 1; vermagic совпадает, поэтому «force» не нужен |
| Подписи | `CONFIG_MODULE_SIG` не установлен — подпись не требуется |

## Как собрано (воспроизведение)

`./build.sh` — автоматизирует весь процесс:

1. **Ядро**: исходники `linux-4.9.118` (kernel.org) + `.config`, извлечённый из
   ядра Pendoo через `IKCFG_ST` (`pd_kernel_config.txt`), с правкой
   `CONFIG_BT_HCIBTUSB=m`.
2. **Тулчейн**: Bootlin `aarch64--glibc--stable-2024.05-1` (gcc 13.3, aarch64).
3. **Host-инструменты**: `bc`, `flex`, `bison` из deb-пакетов Debian,
   распакованные `dpkg -x` в локальный каталог (root не нужен).
4. **Патч dtc**: в 4.9 `scripts/dtc/dtc-lexer.lex.c` определяет `YYLTYPE yylloc;`
   — при gcc ≥ 10 (-fno-common) ломается линковка; заменено на `extern`.
5. `make prepare` + `make scripts` (modpost, genksyms).
6. Композитная сборка (`Kbuild`):
   ```
   obj-m := btusb_all.o
   btusb_all-y := btusb_core.o btintel.o btbcm.o btrtl.o
   ```
7. `objcopy -R __versions` (см. выше).

## Установка в образ

✅ **Встроено** (обновление `redbox-atv-1.0-20261203.img`, 2026-12-03,
sha256 `676cac7861a9b30ad0a73dd0c74c5b111d22ce5ea72f039d1ffde13de95b5a2d`):
- `/system/lib/modules/btusb.ko` (записан через debugfs, sha проверен после
  записи и после sparse-раундтриса)
- `/system/etc/init/btusb.rc` — init каталога `/system/etc/init` парсится
  автоматически (Android 8+ `ParseConfig`):
  ```
  on property:sys.boot_completed=1
      insmod /system/lib/modules/btusb.ko
  ```
- режимы файлов: полные 0100644 (sif голым 0644 портит биты типа файла —
  e2fsck ловит; ставить через `sif ... mode 33188`)

## Ограничение HAL (важно)

BT-стек Android в этой прошивке полный (Bluetooth.apk, HIDL HAL 1.0, feature-xml),
раздел «Пульты и аксессуары» в настройках будет. Но HAL
(`android.hardware.bluetooth@1.0-impl`) заточен под **UART H4** (`/dev/ttyS1`,
см. `init.bluetooth.common.rc`) — для combo-модулей. Доступ HAL к USB hci0
требует проверки/патча impl-библиотеки (отдельная задача).

## Требования к свисткам

- Генерик/CSR8510 — без firmware, работают сразу.
- Realtek/Broadcom/Intel — код firmware-loading вкомпилирован, но сами файлы
  firmware (например `rtl_bt/*.bin`) в прошивке отсутствуют — при необходимости
  добавить в `/system/etc/firmware`.
