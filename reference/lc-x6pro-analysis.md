# LC-X6PRO-4Gddr-20190819.img — анализ (основа Android TV 1.2)

Дата анализа: 2026-12-04, источник: `Pendoo_x6_pro_4GB_Allwinner_H6_20190819.zip`
(внутри `LC-X6PRO-4Gddr-20190819.img`, readme от chinagadgetsreviews.com).
Проверено пользователем: **этот образ реально загружается на Redbox Mini 6 v1**.

## Роль в проекте

`ATV_PendooX6_2.1.19` (основа ATV 1.1) **на боксе не загружается**: по краш-логу
пользователя u-boot доходит до передачи управления ядру и падает
(`undefined instruction pc=0x40000004`, в регистрах ARM64-код — процессор
исполняет 64-битное ядро в 32-битном режиме, переход ARM32→ARM64 не состоялся).
Разметка GPT из лога (system 2 ГБ, sysrecovery 2 ГБ) точно совпадает с
Pendoo — падала именно Pendoo-цепочка, железо (boot0/DDR 1 ГБ/672 МГц) в порядке.

LC-X6PRO — та же ODM-линейка 20190819, но её цепочка на боксе работает,
поэтому Android TV 1.2 собирается на её базе.

## Структура образа (IMAGEWTY)

- Заголовок 1024 Б, далее 37 записей по 1024 Б (имя @36, len @292, stored @300, offset @308).
- Данные с 0x9800 (38912). Всего 1 657 784 320 Б.
- Разделы (sys_partition.fex, сектора):

| раздел | секторов | MiB | файл |
|---|---|---|---|
| bootloader | 65536 | 32 | boot-resource.fex (лого/ресурсы) |
| env | 32768 | 16 | env.fex |
| boot | 65536 | 32 | boot.fex |
| system | 3145728 | 1536 | system.fex |
| vendor | 491520 | 240 | vendor.fex |
| misc | 32768 | 16 | — |
| recovery | 65536 | 32 | recovery.fex |
| cache | 2097152 | 1024 | — |
| metadata/private/frp/empty/dtbo/media_data/Reserve0/sysrecovery/esm | — | — | dtbo.fex, esm.fex |
| UDISK | до конца | — | данные |

Отличие от Pendoo: system 1,5 ГБ (у Pendoo 2 ГБ), sysrecovery 512 МБ (у Pendoo 2 ГБ),
есть `boot-resource` в разделе bootloader.

## Загрузка

- boot0: DRAM VERSION V2_78, тот же commit-строка что у Pendoo (сборки разные).
- u-boot.fex: **U-Boot 2014.07 (Aug 09 2019 - 14:59:59) Allwinner** (у Pendoo — Jan 02 2020).
- boot.fex = ANDROID! bootimg: kernel 18 825 224 Б @ **0x40080000**, **ramdisk = 0**,
  pagesize 2048, cmdline в заголовке пуст. Rootfs = system-раздел (SAR-схема,
  как у Pendoo) → для Magisk нужна та же схема: добавить ramdisk с magiskinit
  + гекс-патч `skip_initramfs`→`want_initramfs` в ядре.
- env.fex: `root=/dev/mmcblk0p5 init=/init`, `boot_normal=sunxi_flash read 45000000 boot; boota 45000000 boot`.

## Ядро

- **Linux 4.9.118** (zhengzhongming@ubuntu2, gcc 4.9.3 Linaro), SMP PREEMPT.
- **vermagic: `4.9.118 SMP preempt mod_unload modversions aarch64` — идентичен
  Pendoo и нашему `android/btusb/btusb.ko`** → USB-BT модуль переносится без пересборки.
- ARM64 (`ARM\x64` @0x38).

## Userspace (system.fex, sparse 1 518 338 288 Б → raw 1 610 612 736 Б)

- Android 9 (PPR1.181005.003), `p281-userdebug`, test-keys, **build 20190819-181339**,
  security patch 2019-02-05, armeabi-v7a.
- `ro.product.model=X6 PRO`, brand/manufacturer=Amlogic (шаблон ODM), platform=homlet.
- **Фактически Android TV**: priv-app — TvSettings, TvProvider, PrebuiltGmsCorePi (ATV GMS),
  Velvet, Phonesky (Play), GooglePartnerSetup/Backup/Restore, SystemUI, Settings.
- /system/app: Bluetooth, Chrome2, GoogleTTS, **DragonBox** (лаунчер LC, 4 МБ apk),
  GalleryTV, YouTubeTV2, TvdVideo, DragonAgingTV, OTAUpgrade_P, Deviceinfo_H6_9.

## vendor.fex (sparse 76 595 336 Б → raw 251 658 240 Б)

- `android.hardware.bluetooth@1.0-service` + тот же Allwinner HIDL BT impl.
- `/lib`: libbt-realtek.so, libbt-xradio.so, libbt-broadcom.so (без libbt-qualcomm/libbt-vendor)
  → наша замена на libbt-vendor.so (USB BT) из `android/btvendor/` применима 1:1.

## sys_config.fex (кросс-чек GPIO для варианта Б / mainline DTS)

| функция | LC sys_config | Redbox BSP DTS (reference/) | вывод |
|---|---|---|---|
| VBUS USB | `PL05<1><0><default><1>` (usbc1) | PL5 | **PL5 подтверждён** |
| normal LED | `gpio_pin_1 = PL07` (вкл=1) | PL4 | расходится — для Redbox верить BSP |
| standby LED | `gpio_pin_2 = PL04` (выкл=0) | PL7 | расходится — для Redbox верить BSP |
| power key | `gpio_power_key_used = 0` (выкл) | PL6 input | в LC отключён |
| WL_REG_ON | PM03 | PM3 | **подтверждён** |
| WL_HOST_WAKE | PM00 | PM0 | подтверждён |

LED-назначение у LC зеркальное к Redbox BSP — LC собирался под другую плату,
при фиксе DTB (вариант Б) ориентируемся на Redbox BSP DTS (PL4 normal, PL7 standby).

IR power codes LC (0x57, 0x1a, 0x4d, 0x51, …) — не совпадают с Redbox-набором,
пульт Redbox обрабатывается штатно (r_ir + rc-tanix-tx5max / наши keylayouts).

## План Android TV 1.2 (LC base)

1. boot.fex: Magisk-ramdisk + гекс-патч want_initramfs (схема ATV 1.1, `make_magisk_boot.py`).
2. system: Magisk APK, Projectivy Launcher, 147 CA, 25 IR-кейлаутов,
   `btusb.ko` + `btusb.rc` (совместим — vermagic тот же), аккуратный debloat (не трогать
   leanback-инфраструктуру LC: TvSettings/TvProvider/GMS).
3. vendor: 3 × libbt-*.so → libbt-vendor.so, bt_vendor.conf (HCIDevice=0, Type=hci).
4. Сборка IMAGEWTY по геометрии LC (заголовок/записи как у Pendoo, 37 записей),
   верификация V*-сумм, контрольный разбор образа.
5. Релиз v1.2 + зеркала + 4PDA.
