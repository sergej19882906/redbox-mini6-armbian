# NOTICE — происхождение и лицензии компонентов

Этот репозиторий смешивает собственный код и сторонние компоненты. Собственный код
(скрипты, CI-workflows, утилиты `android/tools/`, DTS, документация) — под [MIT](LICENSE).
Всё стороннее перечислено ниже и распространяется на условиях своих лицензий.

## Исходный код

| Компонент | Откуда | Лицензия |
|---|---|---|
| `reference/xr819-bsp/`, снапшот драйвера в `wifi/xradio/` | Xradio BSP (XR819 SDIO Wi-Fi) | GPL-2.0 (© Xradio Technology Co., Ltd) |
| mainline-порт драйвера XR819 | [fifteenhex/xradio](https://github.com/fifteenhex/xradio) | GPL-2.0 |
| `android/btvendor/jni/` (источники libbt-vendor) | Android/AOSP BT vendor-стек | Apache-2.0 (© Broadcom Corporation и др.) |
| `patches/ffmpeg-v4l2request/` | патчсет v4l2-request для FFmpeg (Jonas Karlman) | LGPL-2.1+ (в составе FFmpeg) |
| `dts/sun50i-h6-redbox-mini6.dts` | на базе mainline DTS Tanix TX6 (ядро Linux) | GPL-2.0 |
| Android-проект Magisk | [topjohnwu/Magisk](https://github.com/topjohnwu/Magisk) v31.1 (патченный boot) | GPL-3.0 (внешний вход сборки, в репо не лежит) |

## Бинарные файлы

| Компонент | Откуда | Условия |
|---|---|---|
| `wifi/xradio/firmware/*.bin` (XR819: boot/fw/sdd) | прошивки Xradio/Allwinner, как распространяются в BSP/Armbian | бинарные блобы производителя; распространяются как есть |
| `android/btusb/btusb.ko`, `wifi/xradio/xradio_wlan.ko` | собраны из GPL-исходников (см. `android/btusb/`, `wifi/xradio/`) | GPL-2.0 |
| `android/btvendor/libbt-vendor.so` | собран из Apache-2.0-исходников `android/btvendor/jni/` | Apache-2.0 |
| `android/cacerts-2026/` | Mozilla included CA list, конвертировано в формат Android | MPL-2.0 |
| `reference/*.dts|dtb` | заводские device tree из BSP-прошивок (Redbox A9, velcom, Pendoo, LC-X6PRO) | бинарные артефакты BSP Allwinner, только для справки |
| `reference/ir-keylayouts/*.kl` | извлечены из BSP/Android-прошивок | артефакты вендора, только для справки |

## Не входит в репозиторий (внешние входы сборки)

| Компонент | Откуда | Условия |
|---|---|---|
| `LC-X6PRO-4Gddr-20190819.img` (база Android TV) | проприетарная прошивка Pendoo/LC-X6PRO | собственность вендора; зеркало для восстановления вашей же приставки — [Яндекс.Диск](https://yadi.sk/d/-Ntlff2JdyvDLA) |
| `ProjectivyLauncher-4.74.apk` | официальный дистрибутив автора (Projectivy) | проприетарный; зеркало — [папка Яндекс.Диска](https://yadi.sk/d/QIc2IikOeLIFSQ) |
| `Magisk-v31.1.apk` | [github.com/topjohnwu/Magisk](https://github.com/topjohnwu/Magisk/releases) | GPL-3.0 |
| Armbian / LibreELEC | собираются из [armbian/build](https://github.com/armbian/build) и [LibreELEC/LibreELEC.tv](https://github.com/LibreELEC/LibreELEC.tv) | лицензии соответствующих проектов |

## Отказ от ответственности

Прошивки предоставляются «как есть», без каких-либо гарантий. Прошивка Android TV
полностью затирает eMMC — сохраняйте оригинальную прошивку своей приставки заранее.
Автор не аффилирован с Redbox, A1/Velcom, Tanix, Pendoo, Allwinner, Xradio.
