# Пересборка образов Redbox Mini 6 (v1)

Дата: 2026-12-06. Чек-лист входных файлов и порядок действий для воспроизводимой сборки.

## Linux (Armbian / LibreELEC) — всё в репозитории, внешних входов нет

- **Armbian (minimal / LXQt)**: [armbian/build](https://github.com/armbian/build), тег `v26.8.0-trunk.424`,
  `BOARD=tanix-tx6 BRANCH=current RELEASE=trixie KERNELBRANCH=tag:v6.18.40` — параметры в
  [`.github/workflows/armbian.yml`](.github/workflows/armbian.yml). Свой DTB инъектируется после сборки
  (`scripts/inject-dtb.sh`, исходник `dts/sun50i-h6-redbox-mini6.dts`, сборка DTB — секция в [README](README.md)).
- **LibreELEC**: [LibreELEC/LibreELEC.tv](https://github.com/LibreELEC/LibreELEC.tv), тег `12.95.1`,
  устройство `tanix-tx6`; DTB — `scripts/inject-le-dtb.sh`.
- **mpv с v4l2-request**: `scripts/build-mpv-v4l2req.sh` + патчи `patches/ffmpeg-v4l2request/`.
- **Драйвер XR819**: снапшот BSP-драйвера, прошивки и собранный `xradio_wlan.ko` (6.18.40-current-sunxi64) — `wifi/xradio/`.
- **Быстрая пересборка из готовых баз v1.2** (только замена DTB): `.github/workflows/deliver-v13-le-lxqt.yml`.

Пересборка ядра Linux: добавить `KERNEL_CONFIGURE=yes` в параметрах запуска `armbian.yml`
(например, для перевода `CONFIG_DWMAC_SUN8I` из `=y` в `=m` — тест воркараунда перезагрузки H6).

## Android TV (redbox-atv-1.2) — инструменты в репо, входные файлы отдельно

Весь конвейер: `android/tools/` — `sp2raw.py`, `sparse_enc.py`, `assemble_lc.py`, `assemble_atv2.py`,
`make_magisk_boot.py`, `verify12.py`; геометрия IMAGEWTY и схема правок описаны в
[`android/tools/README.md`](android/tools/README.md).

### Входные файлы (в Git НЕ входят)

| # | Файл | Откуда | Примечание |
|---|---|---|---|
| 1 | **LC-X6PRO-4Gddr-20190819.img** | только локальная копия (заводская прошивка) | база всего ATV-образа; хранить обязательно, записать её sha256 здесь при удобстве |
| 2 | **Magisk-v31.1.apk** | [github.com/topjohnwu/Magisk/releases/tag/v31.1](https://github.com/topjohnwu/Magisk/releases/download/v31.1/Magisk-v31.1.apk) | из APK берутся `libmagiskinit.so`, `magisk.xz`, `init-ld.xz` |
| 3 | **allwinner_imagewty.py** | [ChrisHughes/allwinner-image-tool, ветка main](https://raw.githubusercontent.com/ChrisHughes/allwinner-image-tool/main/allwinner_imagewty.py) | распаковка/сборка IMAGEWTY |
| 4 | **awimg.py** | [well0nez/magcubic-root, ветка master](https://raw.githubusercontent.com/well0nez/magcubic-root/master/awimg.py) | замена разделов, пересчёт V-сумм |
| 5 | **ProjectivyLauncher-4.74.apk** | зеркало: [папка Яндекс.Диска](https://yadi.sk/d/QIc2IikOeLIFSQ) | официальный дистрибутив автора; кладётся в `/system/app` |
| 6 | (опц.) исходники BSP-ядра 4.9.118 | Allwinner BSP / форумы | нужны только для пересборки `btusb.ko`/`xradio_wlan.ko`; готовые `.ko` уже в репо (`android/btusb/`, `wifi/xradio/`) |

Загрузка входов одним блоком:

```bash
mkdir -p ~/rb6-inputs && cd ~/rb6-inputs
curl -LO https://github.com/topjohnwu/Magisk/releases/download/v31.1/Magisk-v31.1.apk
curl -LO https://raw.githubusercontent.com/ChrisHughes/allwinner-image-tool/main/allwinner_imagewty.py
curl -LO https://raw.githubusercontent.com/well0nez/magcubic-root/master/awimg.py
# LC-X6PRO-4Gddr-20190819.img и ProjectivyLauncher-4.74.apk — из локальной копии / зеркала Яндекс.Диска
```

### Порядок сборки ATV 1.2

1. Распаковать базу: `python3 allwinner_imagewty.py x LC-X6PRO-4Gddr-20190819.img` → `LC/`
2. Пропатчить boot (Magisk): `python3 make_magisk_boot.py` (схема и hexpatch — `android/tools/README.md`)
3. Правки system/vendor (btusb, CA, IR, Projectivy, debloat, build.prop, libbt-vendor) — `assemble_lc.py`
4. Собрать образ: `python3 assemble_lc.py` (REPL boot/system/vendor, пересчёт Vboot/Vsystem/Vvendor)
5. Проверить: `python3 verify12.py` (image_size, 8 V-сумм, bootimg, sparse, идентичность 34 нетронутых записей)
6. Итоговый sha256 зафиксировать в `checksums/`

### Что уже в репозитории (ничего докачивать не нужно)

- `android/btusb/` — `btusb.ko` (композит btusb+btintel+btbcm+btrtl для 4.9.118) + `Kbuild` + `build.sh`
- `android/btvendor/` — исходники `libbt-vendor.so` (NDK-проект) + собранная библиотека + `bt_vendor.conf`
- `android/cacerts-2026/` — 147 свежих CA-сертификатов
- `reference/ir-keylayouts/` — 25 раскладок ИК-пультов
- `reference/*.dts|dtb` — заводские device tree (Redbox A9, velcom, Pendoo, LC-X6PRO dummy)
