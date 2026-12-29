# Утилиты конвейера пересборки Android (H6 BSP)

Дата: 2026-12-03 (Минск). Проверено round-trip'ом на vendor-разделе Pendoo ATV 2.1.19.

## `sp2raw.py` — sparse → raw (Allwinner-вариант Android sparse)

Формат: заголовок 28 Б `<IHHHHIIII>` (magic 0xED26FF3A, ver, ver, fhsz=28, chsz=12,
blk_sz, total_blks, total_chunks, cksum); чанк-заголовок 12 Б `<HHII>`
(тип u16, резерв u16, nblk u32, total_size u32 **включая заголовок**).
Типы: 0xCAC1 RAW, 0xCAC2 FILL (4 байта на блок), 0xCAC3 DONT_CARE (нули), 0xCAC4 CRC32 (skip).
Использование: `python3 sp2raw.py system.fex system_raw.img`

## `sparse_enc.py` — raw → sparse (обратное преобразование, написано нами)

Zero/одинаковые 4-байтовые области кодируются как FILL, остальное — RAW чанки по 8192 блоков.
Использование: `python3 sparse_enc.py system_new_raw.img system_new.fex`

## Перепаковка .img (IMAGEWTY)

`/tmp/mega/awtool/allwinner_imagewty.py` (клон ChrisHughes/allwinner-image-tool) — распаковка,
`/tmp/mega/magroot/awimg.py` (well0nez/magcubic-root) — замена разделов + пересчёт
V-файлов (4-байтовая сумма u32 LE слов файла, выровненного по 4; `Vsystem.fex` → `system.fex`).

## Проверено

- `pd/vendor.fex` → raw → sparse → raw: побайтовое совпадение (round-trip OK).
- Багфикс: FILL-чанк в sp2raw должен разворачиваться в `nblk*blk_sz` байт, а не `4*nblk`.

## Обновление 2026-12-03: пересборка ATV-образа Pendoo (system grew)

`replace` в awimg.py работает только в пределах исходного слота файла. Новый
system.fex (918 078 564 Б против 905 602 384 у оригинала) в слот не влезает,
поэтому сборка идёт скриптом `assemble_atv.py` (в этом каталоге):

1. Prefix (всё до system.fex) копируется из оригинала байт-в-байт; в нём патчатся:
   - `image_size` в главном заголовке (offset 24) = новый размер образа;
   - заголовок `sunxi.fex` (stored/original_length, поля на +292/+300 от начала
     1024-байтного file header);
   - заголовок `system.fex` (stored = align8(len), original_length = len);
   - данные sunxi.fex на месте + заполнитель 0xCD до следующего файла.
2. Данные system.fex пишутся по исходному смещению, паддинг до 512-границы — 0xCD.
3. `Vsystem.fex` (16 Б: 4-байтовая сумма u32 LE + 12 нулей) пересчитывается.
4. Хвост оригинала (от старого Vsystem+16 до EOF) копируется как есть — он
   сдвигается на delta = new_vsys_off − old_vsys_off.
5. Offset-поля (file header +308) Vsystem и всех последующих файлов += delta.

## Фактическая геометрия IMAGEWTY у Pendoo ATV 2.1.19 (проверено diff'ом repack)

- Смещения данных файлов выровнены по 512; хранимая длина stored = align8(len).
- Промежутки (align-хвосты слота и хвост образа) заполнены байтами 0xCD.
- Хвосты 1024-байтных file header'ов (с +384 до конца) заполнены 0xFF.
- `V*.fex` — ровно 16 Б (4 Б суммы + 12 нулей); для sunxi.fex (DTB) V-файла нет.
- image_size в главном заголовке равен полному размеру файла образа.

## Проверено на финальном образе

- Round-trip system: raw → sparse (sparse_enc.py, FILL-серии рвутся при смене
  значения заполнения — багфикс 2026-12-03) → raw: побайтовое совпадение.
- 35 из 37 файлов образа побайтно идентичны оригиналу; sunxi/system — заменены.
- Vsystem checksum совпадает с пересчитанной; image_size == размеру файла.

## Root через Magisk (legacy SAR, boot без ramdisk)

`make_magisk_boot.py` — репликация `assets/boot_patch.sh` из Magisk v31.1 для
случая «boot без ramdisk + system-as-root (Android 9)»:

1. Kernel hexpatch (LEGACYSAR): `skip_initramfs\0` → `want_initramfs\0`
   (единственное вхождение в BSP-ядре 4.9.118, проверено).
2. Ramdisk создаётся с нуля (cpio newc, gzip — в ядре только CONFIG_RD_GZIP=y,
   RD_LZ4 нет): `/init` = magiskinit (статический ARM ELF из APK
   `lib/armeabi-v7a/libmagiskinit.so`), `overlay.d/sbin/magisk.xz`,
   `overlay.d/sbin/init-ld.xz`, `.backup/.magisk` = config.
3. config: `KEEPVERITY=false, KEEPFORCEENCRYPT=false, RECOVERYMODE=false,
   VENDORBOOT=false, PREINITDEVICE=UDISK` (/data = by-name/UDISK, из
   `vendor/etc/fstab.sun50iw6p1`; DT-fstab покрывает только vendor).
4. Новый boot-заголовок: ramdisk_size = len(gz cpio), ramdisk_addr сохранён
   (0x42000000), id[0..4] = sha1(kernel). dt_size=1 в оригинале — артефакт
   пекера, DTB-блоба в boot нет (проверено: ядро+паддинг = весь файл).

`assemble_atv2.py` — генерализованная сборка образа с заменой нескольких
файлов (boot/sunxi/system) и ростом слотов; supersedes `assemble_atv.py`.

`assemble_atv3.py` — развитие atv2 (база Pendoo ATV 2.1.19): REPL включает
также `vendor.fex → vendor_new.fex` (USB libbt-vendor). Собирал ATV 1.1
(`redbox-atv-1.1-20261203.img`). Актуальная сборка ATV 1.2 — на базе LC-X6PRO
через `assemble_lc.py` (см. ниже).
Схема: offset_i = orig_offset_i + накопленный сдвиг, прирост сдвига считается
от НЕсдвинутого оригинального offset (иначе двойной учёт), гэпы оригинала
сохраняются, Vboot/Vsystem пересчитываются, хвост 0xCD до 512.

## Проверено на финальном образе (redbox-atv-1.0-20261203.img)

- boot.fex из образа == boot_magisk.fex; заголовок ANDROID! валиден,
  want_initramfs присутствует, skip_initramfs отсутствует, gzip-ramdisk
  распаковывается в валидный cpio (init=ELF, config на месте).
- sunxi.fex / system.fex совпадают с исходниками; остальные 33 файла
  побайтно идентичны оригиналу (кроме Vboot/Vsystem — новые суммы).
- image_size == размер файла; перекрытий нет.

## Сборка ATV 1.2 на базе LC-X6PRO (assemble_lc.py / verify12.py)

База: LC-X6PRO-4Gddr-20190819.img (реальный рабочий образ для Redbox Mini 6,
в отличие от Pendoo ATV 2.1.19, который на боксе падает до ядра).

Геометрия IMAGEWTY у LC отличается от Pendoo:
- ровно 37 записей (таблица 1024+37×1024, имя @36);
- поля записи — **u64**: @292 = stored (align16 от orig), @300 = original, @308 = offset;
- данные с 38912, гэпы/хвост 0xCD, V*.fex = 16 Б (u32 LE суммы + 12 нулей);
- image_size @24 = размер файла.

Схема правок (REPL): boot.fex → boot_magisk_lc.fex (Magisk v31.1, pagesize
2048, ramdisk_addr 0x42000000; hexpatch skip_initramfs→want_initramfs —
вхождение в BSP-ядре 4.9.118 LC на 0xd97b9e, единственное), system.fex →
system_new_lc.fex, vendor.fex → vendor_new_lc.fex. Незаменённые 34 записи
копируются побайтово, Vboot/Vsystem/Vvendor пересчитываются.

Правки system (debugfs): btusb.ko + btusb.rc, 147 свежих CA (139 старых
удалены), 30 IR-keylayout, Projectivy 4.74 в /system/app, Magisk APK,
build.prop (Redbox Mini 6 / redbox-atv-1.2), деблот OTAUpgrade_P +
DragonAgingTV. Vendor: 5×libbt-*.so = наш USB libbt-vendor.so +
bt_vendor.conf (HCIDevice=0, Type=hci).

Проверка verify12.py на финале redbox-atv-1.2-20261204.img
(1 672 360 448 Б, sha256 a9d6ae3f9201a1050b8eb7b7f2040d0de9c0fd6079012c4e524f07ec0fe33a04):
image_size == filesize, все 8 V-сумм OK, bootimg pagesize 2048, ramdisk
235496 B (gzip cpio с magiskinit), ядро отличается от оригинала ровно
4 байтами патча, system/vendor — валидные sparse, sunxi.fex идентичен
оригиналу.

## ATV 1.3: что добавлено (ветка atv-image-improvements)

1. Свежий софт через `fetch_components.sh` + `atv_components.env` (latest GH-релизы, fallback-URL):
   Projectivy Launcher, Magisk (v31.1+), VLC (arm64), ByeByeDPI, ViMusic, YoWindow, SmartTubeNext (YouTube без рекламы).
2. Доп. IR-раскладки: `android/keylayouts-extra/` (gamepad, air-mouse, Xiaomi BT remote).
3. USB-Ethernet: `android/usb-eth/` (asix.ko + r8152.ko против ядра 4.9.118, как btusb).
4. Приватность/деблот: `debloot.list` (GMS/OTA/проприетарщина), `privacy.prop` в build.prop.
5. Меньше размер: `cleanup.list` (видео/обои/звуки из /system).
6. Сборка: `build_system_atv.sh <system_raw> <vendor_raw> <staging> <out>` — debugfs-апдейт + repack в sparse.
7. CI: job `atv-verify` в check.yml — verify12.py против свежего ATV-ассета релиза (ATV_SKIP_ORIG=1).

### Версионирование ATV 1.3
- Имя образа по умолчанию: `redbox-atv-1.3-<YYYYMMDD>.img` (assemble_lc.py, verify12.py).
- Внутри образа: `ro.redbox.atv.version=1.3`, `ro.redbox.build.date=<YYYYMMDD>` в /system/build.prop (build_system_atv.sh).

## Автоматическая сборка ATV на GitHub Actions

`.github/workflows/atv.yml` — полный цикл без root: vendor-база по публичной ссылке
Яндекс.Диска → extract fex → sp2raw → debugfs-патч (`build_atv_ci.py`: APK, keylayouts,
debloot, privacy, libbt-vendor) → Magisk boot → `assemble_lc.py` → `verify12.py` →
xz → attach в релиз. Запуск: Actions → ATV build → Run workflow (release_tag по умолчанию v1.5.2).
