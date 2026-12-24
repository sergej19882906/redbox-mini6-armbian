# Пересборка образов Redbox Mini 6 (v1)

Дата: 2026-12-06. Чек-лист входных файлов и порядок действий для воспроизводимой сборки.

## Linux (Armbian / LibreELEC) — всё в репозитории, внешних входов нет

- **Armbian (minimal / LXQt)**: [armbian/build](https://github.com/armbian/build), тег `v26.8.0-trunk.424`,
  `BOARD=tanix-tx6 BRANCH=current RELEASE=trixie KERNELBRANCH=tag:v6.18.40` — ядро mainline
  [v6.18.40 (stable, kernel.org)](https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git/tag/?h=v6.18.40)
  (зеркало: [gregkh/linux, тег v6.18.40](https://github.com/gregkh/linux/tree/v6.18.40)) — параметры в
  [`.github/workflows/armbian.yml`](.github/workflows/armbian.yml). Свой DTB инъектируется после сборки
  (`scripts/inject-dtb.sh`, исходник `dts/sun50i-h6-redbox-mini6.dts`, сборка DTB — секция в [README](README.md)),
  затем — автонастройка первого старта (`scripts/inject-first-run.sh`: zram-swap, CEC re-init, ИК-карта).
- **LibreELEC**: [LibreELEC/LibreELEC.tv](https://github.com/LibreELEC/LibreELEC.tv), тег `12.95.1`,
  устройство `tanix-tx6`; DTB — `scripts/inject-le-dtb.sh`.
- **mpv с v4l2-request**: `scripts/build-mpv-v4l2req.sh` + патчи `patches/ffmpeg-v4l2request/`.
- **Драйвер XR819**: снапшот BSP-драйвера, прошивки и собранный `xradio_wlan.ko` (6.18.40-current-sunxi64) — `wifi/xradio/`;
  исходник — mainline-порт [fifteenhex/xradio @ 3ce657a](https://github.com/fifteenhex/xradio/tree/3ce657ae533e2213f6fda2297da1598fa11d7a03).
- **Быстрая пересборка из готовых баз v1.2** (только замена DTB): история — one-shot workflow `deliver-v13-le-lxqt.yml` (удалён после доставки v1.3); воспроизводится по `scripts/inject-dtb.sh` / `scripts/inject-le-dtb.sh`.

Пересборка ядра Linux (воркараунд перезагрузки H6, кандидат v1.4): в `armbian.yml` есть
вход `dwmac_module` (workflow_dispatch / workflow_call). При `dwmac_module=yes` перед сборкой
в `config/kernel/linux-sunxi64-current.config` дописывается `CONFIG_DWMAC_SUN8I=m` — dwmac-sun8i
станет модулем, выгружаемым при reboot (классический воркараунд «H6 reboot problem», 2019).
Релизный pipeline (`release.yml`) собирает теговые релизы всегда с `dwmac_module: 'yes'`.
HDMI-CEC на H6 в mainline поддерживается: DesignWare HDMI-контроллер умеет CEC, драйвер
`dw-hdmi-cec` включён в конфиге Armbian (`CONFIG_DRM_DW_HDMI_CEC=m`), ядро dw-hdmi само
регистрирует CEC-устройство, cec-клок (`CLK_HDMI_CEC`) уже описан в sun50i-h6.dtsi.
Патч ядра и правка DTB не нужны. Нюанс: после выключения/включения ТВ CEC может ожить
только после перезагрузки бокса (известная особенность HW CEC на H6).
ИК-приёмник (`r_ir`) уже включён в DTB из mainline `sun50i-h6-tanix.dtsi`; карта —
`rc-tanix-tx5max` (строка `linux,rc-map-name` в `dts/sun50i-h6-redbox-mini6.dts`).

## Android TV (redbox-atv-1.2) — инструменты в репо, входные файлы отдельно

Весь конвейер: `android/tools/` — `sp2raw.py`, `sparse_enc.py`, `assemble_lc.py`, `assemble_atv2.py`,
`make_magisk_boot.py`, `verify12.py`; геометрия IMAGEWTY и схема правок описаны в
[`android/tools/README.md`](android/tools/README.md).

### Входные файлы (в Git НЕ входят)

| # | Файл | Откуда | Примечание |
|---|---|---|---|
| 1 | **LC-X6PRO-4Gddr-20190819.img** | прямая ссылка: [Pendoo_x6_pro_4GB_Allwinner_H6_20190819.zip](https://yadi.sk/d/-Ntlff2JdyvDLA) (внутри архива — сам `LC-X6PRO-4Gddr-20190819.img`); также в [папке зеркала](https://yadi.sk/d/QIc2IikOeLIFSQ) | sha256 `c710d2b0a0a19fe0e226ed7fbc95bc9f28dcdaddb1e669b10eec12db4ab4b959`; проверено 2026-12-06: 31 из 37 записей байт-в-байт совпадают с `redbox-atv-1.2-20261204.img`, изменены ровно boot/system/vendor + их V-суммы |
| 2 | **Magisk-v31.1.apk** | [github.com/topjohnwu/Magisk/releases/tag/v31.1](https://github.com/topjohnwu/Magisk/releases/download/v31.1/Magisk-v31.1.apk) | из APK берутся `libmagiskinit.so`, `magisk.xz`, `init-ld.xz` |
| 3 | **allwinner_imagewty.py** | [ChrisHughes/allwinner-image-tool, ветка main](https://raw.githubusercontent.com/ChrisHughes/allwinner-image-tool/main/allwinner_imagewty.py) | распаковка/сборка IMAGEWTY |
| 4 | **awimg.py** | [well0nez/magcubic-root, ветка master](https://raw.githubusercontent.com/well0nez/magcubic-root/master/awimg.py) | замена разделов, пересчёт V-сумм |
| 5 | **ProjectivyLauncher-4.74.apk** | зеркало: [папка Яндекс.Диска](https://yadi.sk/d/QIc2IikOeLIFSQ) | официальный дистрибутив автора; кладётся в `/system/app` |
| 6 | (опц.) исходники BSP-ядра **4.9.118** | [orangepi-xunlong/linux-orangepi, ветка `orange-pi-4.9-sun50iw6`](https://github.com/orangepi-xunlong/linux-orangepi/tree/orange-pi-4.9-sun50iw6) — Allwinner H6 BSP, SUBLEVEL=118 подтверждён по Makefile | нужны только для пересборки `btusb.ko` (ядро Pendoo/LC); `xradio_wlan.ko` собирается против mainline 6.18.40, готовые `.ko` уже в репо |

Загрузка входов одним блоком:

```bash
mkdir -p ~/rb6-inputs && cd ~/rb6-inputs
curl -LO https://github.com/topjohnwu/Magisk/releases/download/v31.1/Magisk-v31.1.apk
curl -LO https://raw.githubusercontent.com/ChrisHughes/allwinner-image-tool/main/allwinner_imagewty.py
curl -LO https://raw.githubusercontent.com/well0nez/magcubic-root/master/awimg.py
curl -LO https://github.com/sergej19882906/redbox-mini6-armbian/raw/main/android/tools/sp2raw.py
curl -LO https://github.com/sergej19882906/redbox-mini6-armbian/raw/main/android/tools/sparse_enc.py
# База: скачать Pendoo_x6_pro_4GB_Allwinner_H6_20190819.zip из папки Яндекс.Диска (выше), распаковать:
# unzip Pendoo_x6_pro_4GB_Allwinner_H6_20190819.zip  → LC-X6PRO-4Gddr-20190819.img
# echo "c710d2b0a0a19fe0e226ed7fbc95bc9f28dcdaddb1e669b10eec12db4ab4b959  LC-X6PRO-4Gddr-20190819.img" | sha256sum -c -
# ProjectivyLauncher-4.74.apk — из той же папки Яндекс.Диска
# (опц.) BSP-ядро 4.9.118 для btusb.ko:
git clone -b orange-pi-4.9-sun50iw6 --single-branch https://github.com/orangepi-xunlong/linux-orangepi linux-4.9.118
curl -LO https://toolchains.bootlin.com/downloads/releases/toolchains/aarch64/tarballs/aarch64--glibc--stable-2024.05-1.tar.xz
```

### Порядок сборки ATV 1.2

1. Распаковать базу: `python3 allwinner_imagewty.py x LC-X6PRO-4Gddr-20190819.img` → `LC/`
2. Пропатчить boot (Magisk): `python3 make_magisk_boot.py` (схема и hexpatch — `android/tools/README.md`)
3. Правки system/vendor (btusb, CA, IR, Projectivy, debloat, build.prop, libbt-vendor) — `assemble_lc.py`
4. Собрать образ: `python3 assemble_lc.py` (REPL boot/system/vendor, пересчёт Vboot/Vsystem/Vvendor)
5. Проверить: `python3 verify12.py` (image_size, 8 V-сумм, bootimg, sparse, идентичность 34 нетронутых записей)
6. Итоговый sha256 зафиксировать в `checksums/`

### Пересборка btusb.ko (опционально, BSP 4.9.118)

`android/btusb/build.sh` против дерева из п.6: конфиг ядра — из Pendoo ATV 2.1.19
(`CONFIG_BT_HCIBTUSB=m` подставляется скриптом), тулчейн — Bootlin `aarch64--glibc--stable-2024.05-1`
(ссылка выше), host-пакеты `bc flex bison`. Верификация символов — по kallsyms работающего ядра
приставки (vermagic `4.9.118 SMP preempt mod_unload modversions aarch64`). Детали — `android/btusb/README.md`.

### Релиз по тегу (v1.4+)

1. `git tag v1.4 && git push origin v1.4` → workflow **release**:
   создаёт черновик релиза с автонотами и запускает сборку minimal / lxqt / LibreELEC
   (через reusable-вызов `armbian.yml` с `release_tag=v1.4`); ресурсы прилетают в черновик сами
2. Проверить ресурсы черновика, поправить описание (таблица + sha256 по образцу v1.3),
   зафиксировать суммы в `checksums/`, затем **Publish** — публикация запустит `yandex-mirror`
   (загрузка + публикация ссылок + очистка папки от устаревших файлов).
   Зеркало запускается автоматически в трёх случаях: публикация релиза (`release: published`),
   обновление ассетов Lakka-воркфлоу (lakka.yml диспетчит его после загрузки ассета)
   и обновление ассетов Armbian-воркфлоу (deliver-джоба arbian.yml диспетчит его после attach).
   Ручной запасной вариант: Actions → yandex-mirror → Run workflow (указать тег)
   или залить файлы на Я.Диск руками
3. Ручная доставка ресурсов в релиз — workflow **deliver-images** (target_tag,
   source_release для копирования с другого релиза или артефакты текущего прогона;
   sha256 проверяются перед загрузкой)
4. Быстрые проверки репо — workflow **check** (py_compile, shellcheck, YAML,
   DTS-guard: перекомпиляция `dts/` против stable v6.18.40 и сверка с `dtb/`)

### Что уже в репозитории (ничего докачивать не нужно)

- `android/btusb/` — `btusb.ko` (композит btusb+btintel+btbcm+btrtl для 4.9.118) + `Kbuild` + `build.sh`
- `android/btvendor/` — исходники `libbt-vendor.so` (NDK-проект) + собранная библиотека + `bt_vendor.conf`
- `android/cacerts-2026/` — 147 свежих CA-сертификатов
- `reference/ir-keylayouts/` — 25 раскладок ИК-пультов
- `reference/*.dts|dtb` — заводские device tree (Redbox A9, velcom, Pendoo, LC-X6PRO dummy)
