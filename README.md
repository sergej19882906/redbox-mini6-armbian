# Образы для TV-приставки Redbox Mini 6 (v1)

🇷🇺 Русская версия · 🇬🇧 [English version](README.en.md)

Готовые образы для **Redbox Mini 6 (v1)** — операторской приставки A1/Velcom (Беларусь)
на **Allwinner H6**, железного клона Tanix TX6. Вариант **1 ГБ RAM**.

- **Linux** (Armbian / LibreELEC) — на SD-карту, Android в eMMC не трогается
- **Android TV** — полная замена прошивки в eMMC через USB (root, USB Bluetooth)

Все образы собираются в GitHub Actions; внутрь каждого внедряется собственный DTB
`sun50i-h6-redbox-mini6.dtb` (1 ГБ RAM + Ethernet AC200).

## Варианты образов

| Образ | Что внутри | Размер (сжат.) |
|---|---|---|
| `redbox-mini6-minimal-*.img.xz` | Armbian 26.8, минимальный сервер, ядро 6.18.40 + **mpv с аппаратным декодированием** (v4l2-request) + **Wi-Fi XR819** (v1.4, reboot-фикс) | ~426 МБ |
| `redbox-mini6-lxqt-*.img.xz` | То же + рабочий стол **LXQt** + Wi-Fi XR819 (v1.4, reboot-фикс) | ~920 МБ |
| `libreelec-redbox-mini6-*.img.xz` | LibreELEC 12.95 (Kodi), устройство tanix-tx6 + **Wi-Fi XR819 встроен** (драйвер xradio собран под ядро LE 7.3.4). Ethernet/CEC/ИК/USB — да | ~168 МБ |
| `redbox-atv-1.2-*.img.xz` | **Android TV 9** (база LC-X6PRO-4Gddr-20190819) + **Magisk root** + **USB Bluetooth** (btusb.ko + libbt-vendor) + **Wi-Fi XR819** (модули xradio + прошивки + автозагрузка HAL уже в образе) + 30 раскладок пультов + Projectivy Launcher (распаковать `xz -d` перед прошивкой) | ~800 МБ |
| `redbox-mini6-lakka-*.img.gz` | **Lakka 6.1** (RetroArch, ретро-консоль): официальный образ Tanix TX6 + наш DTB (1 ГБ RAM, Ethernet AC200, ИК) + **Wi-Fi XR819** (драйвер собран под ядро Lakka 6.18.7 и встроен в SYSTEM — проверьте на железе). Записывать как есть (.gz → gunzip или Rufus) | ~900 МБ |
| `redbox-mini6-velvet-*.img.gz` | **Velvet OS** (Debian 13 trixie, XFCE, ядро 6.18.34): u-boot Tanix TX6 + наш DTB (mem=1024M) + **Wi-Fi XR819** + **видеодекодер cedrus и mpv с аппаратным декодированием** (hwdec=v4l2request, vo=gpu-next). Ethernet/ИК/USB — да. Записывать как есть (.gz → gunzip или Rufus) | ~1753 МБ |

Android TV ставится в **eMMC** (через Phoenix USB Pro / LiveSuit на ПК с Windows),
затирает штатную прошивку. Детали — в [релизе v1.2](https://github.com/sergej19882906/redbox-mini6-armbian/releases/tag/v1.2).


Armbian собирается из [armbian/build](https://github.com/armbian/build), тег `v26.8.0-trunk.424`,
ядро запинено `KERNELBRANCH=tag:v6.18.40`; драйвер AC200 содержится в патчах Armbian.
LibreELEC — из [LibreELEC/LibreELEC.tv](https://github.com/LibreELEC/LibreELEC.tv), тег `12.95.1`.

## Откуда скачать

**[Релиз v1.4 — Linux + Android TV](https://github.com/sergej19882906/redbox-mini6-armbian/releases/tag/v1.4)**:
- `redbox-mini6-minimal-20261206.img.xz` (426 МБ) + `.sha256` — минимальный сервер + **Wi-Fi XR819**, sha256 `827abf38…97c`
- `redbox-mini6-lxqt-20261210.img.xz` (920 МБ) + `.sha256` — LXQt + mpv + **Wi-Fi XR819**, sha256 `eb1b15a1…c02`
- `libreelec-redbox-mini6-20261224.img.xz` (168 МБ) + `.sha256` — LibreELEC (Kodi) + **Wi-Fi XR819 встроен** (драйвер собран под ядро LE 7.3.4), sha256 `b9baf9b7…9a1`
- `redbox-atv-1.2-20261208.img.xz` (800 МБ) + `.sha256` — Android TV 9 (распаковать перед прошивкой), **Wi-Fi XR819 в образе** (стек xradio полный: модули, прошивки, HAL-автозагрузка), sha256 `4ee39547…235`
- `redbox-mini6-lakka-*.img.gz` (~900 МБ) + `.sha256` — **Lakka 6.1 (RetroArch)**: официальный TX6-образ + DTB Redbox (1 ГБ RAM, Ethernet, ИК) + **Wi-Fi XR819 встроен** (модуль собран под ядро Lakka 6.18.7, прошивки в /usr/lib/firmware/xr819 — проверьте на железе)
- `redbox-mini6-velvet-20261224.img.gz` (1753 МБ) + `.sha256` — **Velvet OS (Debian 13 trixie, XFCE)**: u-boot Tanix TX6 + DTB Redbox (mem=1024M) + **Wi-Fi XR819 встроен** (модуль собран под ядро образа 6.18.34) + **cedrus + mpv (hwdec=v4l2request)**, sha256 `a4c97a43…6b37`

Зеркало образов (Яндекс.Диск, публичная папка `redbox-mini6`): https://disk.yandex.ru/d/QIc2IikOeLIFSQ — включая базовый vendor-образ `Pendoo_x6_pro_4GB_Allwinner_H6_20190819.zip` для пересборки ATV.

Главное в v1.4: **исправлена перезагрузка** — драйвер Ethernet `dwmac-sun8i` собран модулем (`CONFIG_DWMAC_SUN8I=m`)
и выгружается перед reboot (в v1.3 перезагрузка не работала). Все Linux-образы = базы v1.3 + reboot-фикс.
Предыдущие сборки — в [релизе v1.3](https://github.com/sergej19882906/redbox-mini6-armbian/releases/tag/v1.3).

## Запись на флешку

```bash
bash scripts/verify-release.sh redbox-mini6-minimal-20261206.img.xz   # проверка суммы (или всей папки с образами)
xz -d redbox-mini6-*.img.xz
sudo dd if=redbox-mini6-minimal-*.img of=/dev/sdX bs=4M status=progress
```

(или Rufus/Etcher — для них `.xz` сначала нужно распаковать)

**Android TV 1.2 (eMMC через USB):**

1. Скачать `.img.xz`, проверить sha256 и **распаковать**: `xz -d redbox-atv-1.2-*.img.xz`
2. ПК с Windows + **Phoenix USB Pro** (или LiveSuit) + драйверы Allwinner USB
3. Выключить приставку → выбрать `.img` → **зажать Recovery/Reset** (утопленная кнопка) → подключить USB-кабель к ПК
3. Прошивка ~2–3 мин; eMMC затирается полностью, откат — оригинальной заводской прошивкой вашей приставки тем же способом (сохраните её заранее)
4. Первый старт — 5–10 минут (оптимизация приложений)

## Зеркала

- **Яндекс.Диск**: https://yadi.sk/d/QIc2IikOeLIFSQ (папка целиком)

## Что работает

- **Wi-Fi** XR819 — из ядра (`xradio`); в DTB добавлен узел SDIO-функции — `wlan0` появляется автоматически (STA/AP, 2.4 ГГц b/g/n)
- **Перезагрузка** — работает в v1.4 (драйвер Ethernet `dwmac-sun8i` модулем, `CONFIG_DWMAC_SUN8I=m`)
- **ИК-приёмник** — узел `r_ir` включён в DTB (карта `rc-tanix-tx5max`); проверка: `apt install ir-keytable && ir-keytable -t` (нажимайте кнопки пульта, scancodes видны в консоли); если кнопки пульта не совпадают — смените карту (`ir-keytable -w /etc/rc_keymaps/<map>.toml -s rc0`)
- **HDMI-CEC** — поддерживается mainline-ядром через `dw-hdmi-cec` (DesignWare HDMI в H6 умеет CEC; `CONFIG_DRM_DW_HDMI_CEC=m` уже включён в конфиге Armbian, cec-клок есть в DTB). Проверка в Armbian: `apt install cec-utils && echo 'on 0' | cec-client -s -d 1`. В LibreELEC — включён в Kodi по умолчанию. Нюанс: после выключения/включения ТВ CEC может ожить только после перезагрузки бокса (известная особенность HW CEC на H6)
- **Bluetooth** — любой USB-донгл (`btusb`), в Armbian и LibreELEC работает «из коробки»; в Android TV — btusb.ko + libbt-vendor («Пульты и аксессуары»)
- **Ethernet** (EMAC + AC200 ePHY) — во всех образах, включая Android TV (DTB i2c3 @ 0x10, pwm1 24 МГц)
- **Видео/аудио** в LibreELEC — аппаратное (CedarX, декодирует сам Kodi); в Armbian и Velvet OS — **mpv + v4l2-request** (cedrus, `vo=gpu-next`)
- **Android TV**: Leanback Launcher + Projectivy, ATV GMS, свежие CA-сертификаты, root (Magisk)

## Настройки после загрузки (Armbian)

- Логин `root` / пароль задаётся при первом старте
- **Автоматически при первом старте** (зашито в образ, `scripts/inject-first-run.sh`):
  zram-swap (обязателен на 1 ГБ RAM), re-init HDMI-CEC, применение ИК-карты `rc-tanix-tx5max`
- Ручной fallback для zram: `armbian-config` → System → Swap → **zram**
- Смена DTB: `/boot/armbianEnv.txt` → строка `fdtfile=`

## Тестирование на железе

Нашли что-то на реальной приставке? Откройте issue по шаблону **«Тест на железе»**.
Закрытые как completed отчёты получают label `hw-confirmed` и попадают в автогенерируемую
[матрицу HW-тестов](docs/hw-matrix.md).

## ⚠️ Про A1-приставки

- Родная прошивка A1 (h6-velcom-20220711) хранится в eMMC; запись образа **на SD-карту** её не трогает
- Никогда не ставьте OTA-обновления от прошивок других операторов

## Файлы репозитория

- `dts/sun50i-h6-redbox-mini6.dts` — исходник Device Tree (база Tanix TX6): 1 ГБ RAM + Ethernet AC200
- `dtb/sun50i-h6-redbox-mini6.dtb` — скомпилированный DTB (25 КБ)
- `android/btusb/` — модуль ядра btusb.ko для BSP-ядра 4.9.118 (композит btusb+btintel+btbcm+btrtl) + скрипт сборки
- `android/btvendor/` — libbt-vendor.so (USB BT vendor-библиотека для HIDL-стека Android) + ndk-проект
- `android/tools/` — сборщики ATV-образа (IMAGEWTY), Magisk-boot, sparse-утилиты
- `android/cacerts-2026/` — 147 свежих CA-сертификатов
- `reference/ir-keylayouts/` — 25 раскладок ИК-пультов
- `wifi/xradio/` — BSP-снапшот драйвера XR819, прошивки и собранный `xradio_wlan.ko` (6.18.40-current-sunxi64)
- `checksums/` — контрольные суммы опубликованных образов
- `scripts/inject-dtb.sh` — внедрение DTB в готовый Armbian-образ
- `scripts/inject-le-dtb.sh` — внедрение DTB в LibreELEC-образ
- `scripts/inject-first-run.sh` — zram/CEC/ИК-автонастройка при первом старте в Armbian-образе
- `scripts/verify-release.sh` — проверка скачанных образов по sha256 (sidecar-файлы или `checksums/`)
- `docs/hw-matrix.md` — автогенерируемая матрица HW-тестов (label `hw-confirmed`)

## Лицензии

Собственный код — [MIT](LICENSE); сторонние компоненты (драйвер XR819, прошивки, база Android TV,
Magisk, Projectivy и др.) — на условиях своих лицензий, происхождение каждого — [NOTICE.md](NOTICE.md).
- `.github/workflows/armbian.yml` — сборка образов в GitHub Actions (вручную через Run workflow, по вызову из других workflow или по пушу; гейт пропускает варианты, уже лежащие на целевом релизе)
- `.github/workflows/release.yml` — релиз по тегу: push тега `v*` → черновик релиза с автонотами + автосборка minimal/lxqt/LibreELEC и привязка ресурсов; публикация релиза запускает зеркало
- `.github/workflows/deliver-images.yml` — переиспользуемая доставка ресурсов в релиз (копирование с другого релиза или из артефактов сборки) с проверкой sha256
- `.github/workflows/check.yml` — быстрые проверки: py_compile, shellcheck, валидация YAML + DTS-guard (перекомпиляция dts/ и сверка с dtb/) + smoke-тесты (sha256 модулей, наличие прошивок, работа verify-release.sh)
- `.github/workflows/hw-confirm.yml` — простановка label `hw-confirmed` закрытым тестам на железе + регенерация `docs/hw-matrix.md`
- `.github/workflows/nightly.yml` — ночная сборка minimal-образа (smoke-тест сборки, только артефакты, без привязки к релизу)
- `.github/workflows/changelog.yml` — регенерация `CHANGELOG.md` из релизов GitHub
- `.github/workflows/pages.yml` — регенерация страницы загрузок `docs/index.html` (GitHub Pages)
- `.github/workflows/yandex-mirror.yml` — автозеркалирование ресурсов последнего релиза на Яндекс.Диск (по publish релиза, вручную или по пушу самого файла) + очистка папки от устаревших файлов

## Как пересобрать

Подробный чек-лист входных файлов и порядок действий — [REBUILDING.md](REBUILDING.md)
(Linux — всё в репозитории; Android TV — инструменты в `android/tools/` + 4 внешних входных файла).

1. **GitHub Actions**: вкладка *Actions* → *Armbian + LibreELEC for Redbox Mini 6 (v1)* → **Run workflow**;
   готовые `.img.xz` появятся в **Artifacts** запуска
2. **Локально**: команды те же, что в workflow; сборка занимает 1–3 часа

## Сборка DTB из исходников

```bash
git clone --depth=1 --filter=blob:none --sparse https://github.com/torvalds/linux
cd linux && git sparse-checkout set arch/arm64/boot/dts/allwinner include/dt-bindings
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
  -I arch/arm64/boot/dts/allwinner -I include \
  ../dts/sun50i-h6-redbox-mini6.dts -o /tmp/rb6-pre.dts
dtc -I dts -O dtb -o sun50i-h6-redbox-mini6.dtb /tmp/rb6-pre.dts
```
