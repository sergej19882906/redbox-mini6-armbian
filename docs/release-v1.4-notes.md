# Release v1.4 notes

[SIZE=5][B]Готовые образы для TV-приставки Redbox Mini 6 (v1) — релиз v1.4[/B][/SIZE]
[SIZE=3]Armbian 26.8 (minimal / LXQt) + LibreELEC + Lakka (RetroArch) + Velvet OS (Debian) + Android TV — Allwinner H6, 1 ГБ RAM[/SIZE]

[SIZE=4][B]Что это[/B][/SIZE]
Полноценные альтернативные прошивки для операторской приставки [B]Redbox Mini 6 v1[/B] (A1/Velcom, клон Tanix TX6).
[LIST]
[*][B]Armbian / LibreELEC[/B] — пишутся на SD-карту (от 4 ГБ), родная Android-прошивка в eMMC не затрагивается
[*][B]Android TV[/B] — полная замена прошивки в eMMC через USB (настоящий Android TV с Leanback Launcher и GMS)
[/LIST]

[SIZE=4][B]Что нового в v1.4 (10.12.2026)[/B][/SIZE]
[LIST]
[*][B]Исправлена перезагрузка[/B] — главная проблема v1.3. Причина: драйвер Ethernet dwmac-sun8i был встроен в ядро и оставлял сетевой контроллер активным на этапе shutdown. Теперь он собран модулем (CONFIG_DWMAC_SUN8I=m) и выгружается перед перезагрузкой — [B]reboot работает[/B] (проверено на железе).
[*][B]HDMI-CEC[/B] — подтверждена работа на mainline-ядре через dw-hdmi-cec (CONFIG_DRM_DW_HDMI_CEC=m уже в ядре): пульт ТВ управляет приставкой и наоборот. Нюанс: после выкл/вкл ТВ CEC оживает после reboot бокса.
[*][B]Lakka 6.1 (RetroArch) добавлен в релиз[/B] — ретро-консоль: RetroArch 1.22.2 на ядре 6.18.7, DTB Redbox Mini 6 (1 ГБ RAM, Ethernet AC200, ИК) + [B]Wi-Fi XR819 встроен[/B] (проверьте на железе)
[*]Все Linux-образы пересобраны на ядре 6.18.40 с фиксами v1.3 (Wi-Fi XR819, Ethernet AC200, USB-питание) + reboot-фикс
[*]LibreELEC 12.95.1 (LE13 Beta1) — актуальная база до выхода 13.0 stable. Обновление 24.12: [B]Wi-Fi XR819 встроен[/B] (драйвер xradio собран под ядро LE 7.3.4) — прошивка с Wi-Fi, нужен тест на железе
[*][B]Velvet OS (Debian 13 trixie) добавлен в релиз[/B] — XFCE на ядре 6.18.34, u-boot Tanix TX6, DTB Redbox Mini 6 (mem=1024M), [B]Wi-Fi XR819 встроен[/B] (модуль собран под ядро образа и добавлен в rootfs)
[*]Android TV 1.2 теперь в сжатом виде: [B].img.xz (800 МБ вместо 1594 МБ)[/B] — перед прошивкой распаковать
[/LIST]

[SIZE=4][B]Состав релиза[/B][/SIZE]
[LIST]
[*][B]redbox-mini6-minimal-20261206.img.xz[/B] (426 МБ) — Armbian 26.8 минимальный сервер + Wi-Fi XR819
[*][B]redbox-mini6-lxqt-20261210.img.xz[/B] (920 МБ) — Armbian 26.8 + рабочий стол [B]LXQt[/B] + mpv + Wi-Fi XR819
[*][B]libreelec-redbox-mini6-20261224.img.xz[/B] (168 МБ) — LibreELEC 12.95 (Kodi). Ethernet/CEC/ИК/USB — работают; [B]Wi-Fi XR819 встроен[/B] (драйвер xradio собран под ядро LE 7.3.4 и добавлен в SYSTEM — проверьте на железе: wlan0 должен появиться)
[*][B]redbox-atv-1.2-20261208.img.xz[/B] (800 МБ) — [B]Android TV 9[/B] + root + USB Bluetooth (перед прошивкой: [B]xz -d[/B])
[*][B]redbox-mini6-lakka-20261221.img.gz[/B] (900 МБ) — [B]Lakka 6.1 (RetroArch)[/B]: официальный образ Tanix TX6 + наш DTB (1 ГБ RAM, Ethernet AC200, ИК). Бонус-вариант «ретро-консоль»: полная скорость PSX/SNES/Mega Drive, Dreamcast/N64 — на грани. [B]Wi-Fi XR819 встроен[/B]: драйвер xradio собран под ядро Lakka 6.18.7 и добавлен в SYSTEM, прошивки в /usr/lib/firmware/xr819 (проверьте на железе: wlan0 должен появиться). Записывается как есть: gunzip → dd (или Rufus/Etcher понимают .gz)
[*][B]redbox-mini6-velvet-20261224.img.gz[/B] (1753 МБ) — [B]Velvet OS[/B] (Debian 13 trixie, XFCE, ядро 6.18.34): u-boot Tanix TX6 + DTB Redbox Mini 6 (mem=1024M). [B]Wi-Fi XR819 встроен[/B]: модуль собран под ядро образа и добавлен в rootfs (проверьте на железе: wlan0 должен появиться). [B]Видеодекодер cedrus + mpv с аппаратным декодированием[/B] (hwdec=v4l2request, vo=gpu-next — конфиг уже в образе). Ethernet/ИК/USB — работают. Записывается как .gz: gunzip → dd (или Rufus/Etcher понимают .gz)
[*]контрольные суммы *.sha256 рядом с каждым образом
[/LIST]

[SIZE=4][B]Контрольные суммы[/B][/SIZE]
[LIST]
[*]minimal: [B]827abf38e6e030f35fd3293bbcf1dc2d52190ffea0e1cf8bcab5620693c4197c[/B]
[*]Lakka 6.1 (.img.gz): [B]534397a1aa0ebe45185e2fe410067f115265fbe44e956d923ba96b198571e0b8[/B]
[*]Velvet OS (.img.gz): [B]a4c97a43964e7a60cace165e468528b16865c3b9a7e6d3d87e5c6776847c6b37[/B]
[*]lxqt: [B]eb1b15a147c6199ce220efbec0516c366437d83588a5b4d56d50441d207d0c02[/B]
[*]LibreELEC: [B]b9baf9b7af9d64c6932c93fce61ee0ef57c5ae2b61f107b8b73787a50b0799a1[/B]
[*]Android TV 1.2 (.img.xz): [B]4ee39547a0fdc9e2ff05f9e61bb8e45cc57f9a3c500cad88f80e6f4454cd7235[/B]
[/LIST]

[SIZE=4][B]Что внутри Linux-образов[/B][/SIZE]
[LIST]
[*]Ядро [B]6.18.40[/B] (mainline + патчи Armbian для sun50i-h6), драйвер Ethernet dwmac-sun8i модулем ([B]reboot-фикс[/B])
[*]Собственный DTB [B]sun50i-h6-redbox-mini6.dtb[/B]: 1 ГБ RAM, [B]Ethernet AC200[/B] (i2c3 @ 0x10, pwm1 24 МГц), USB VBUS, светодиоды, кнопка питания, [B]Wi-Fi XR819[/B]
[*]GPU Mali-T720 — [B]panfrost[/B] (рабочий стол ускоряется)
[*]Видеодекодер [B]cedrus[/B] (V4L2) + [B]mpv с hwdec=v4l2request, vo=gpu-next[/B] — в образах Armbian (minimal/LXQt) и Velvet OS; в LibreELEC аппаратное декодирование — в самом Kodi (CedarX); в Lakka отдельного mpv нет
[*]Bluetooth — любой USB-донгл (btusb), из коробки
[/LIST]

[SIZE=4][B]Что внутри Android TV 1.2[/B][/SIZE]
[LIST]
[*]База: [B]оригинальная прошивка LC-X6PRO-4Gddr-20190819[/B] (Android 9) — заводская для этого железа
[*][B]Root через Magisk v31.1[/B] ([B]USB Bluetooth из коробки[/B]: btusb + libbt-vendor)
[*][B]Wi-Fi XR819 работает из коробки[/B] — модули xradio_mac/core/wlan и прошивки (fw/boot/etf/sdd_xr819) уже в образе, HAL загружает их автоматически при включении Wi-Fi в настройках
[*][B]30 раскладок ИК-пультов[/B] (Redbox, TX6, T95, X96, H6, Pendoo и др.) + геймпады
[*][B]Projectivy Launcher 4.74[/B] предустановлен (лаунчер Android TV не тронут)
[*][B]147 свежих CA-сертификатов[/B] (2026) — Google Play и HTTPS работают
[*]Вычищен мусорный софт (debloat: OTAUpgrade_P, DragonAgingTV); GMS/Leanback/Katniss не тронуты
[/LIST]

[SIZE=4][B]Ограничения (mainline)[/B][/SIZE]
[LIST]
[*][B]Wi-Fi XR819[/B] — работает во всех пяти Linux-образах (Armbian minimal/LXQt, LibreELEC, Lakka, Velvet OS) [B]и в Android TV 1.2[/B] (стек xradio полный: модули + прошивки + автозагрузка HAL — проверено по составу образа); чип слабый — скорость и дальность средние (свойство железа)
[*][B]Перезагрузка[/B] — в v1.4 исправлена (dwmac-sun8i модулем); выключение/включение — работают
[*]LibreELEC/Armbian не трогают Android в eMMC — откат возможен всегда
[/LIST]

[SIZE=4][B]Скачать[/B][/SIZE]
[B]GitHub Releases — основной источник, всё в одном релизе v1.4:[/B]
[URL]https://github.com/sergej19882906/redbox-mini6-armbian/releases/tag/v1.4[/URL]
[LIST]
[*]redbox-atv-1.2-20261208.img.xz — Android TV 1.2 (800 МБ, распаковать перед прошивкой)
[*]redbox-mini6-minimal-20261206.img.xz — Armbian minimal (426 МБ)
[*]redbox-mini6-lxqt-20261210.img.xz — Armbian LXQt (920 МБ)
[*]libreelec-redbox-mini6-20261224.img.xz — LibreELEC + Wi-Fi (168 МБ)
[*]redbox-mini6-velvet-20261224.img.gz — Velvet OS (Debian 13, XFCE) + Wi-Fi + mpv/cedrus (1753 МБ)
[*]контрольные суммы *.sha256 рядом с каждым образом
[/LIST]

[B]Зеркало Яндекс.Диск — папка целиком:[/B] [URL=https://yadi.sk/d/QIc2IikOeLIFSQ]https://yadi.sk/d/QIc2IikOeLIFSQ[/URL]

[SIZE=4][B]Как записать[/B][/SIZE]
[B]Armbian / LibreELEC (SD-карта):[/B]
[LIST=1]
[*]Скачать .img.xz и проверить контрольную сумму ([B]sha256sum -c *.sha256[/B])
[*]Распаковать: [B]xz -d *.img.xz[/B]
[*]Записать на SD-карту (Rufus/Etcher — или [B]dd if=*.img of=/dev/sdX bs=4M status=progress[/B])
[*]Вставить в приставку, загрузиться (root, пароль задаётся при первом старте)
[/LIST]
Armbian рекомендует: [B]armbian-config[/B] → System → Swap → zram (обязательно на 1 ГБ RAM).

[B]Lakka 6.1 (SD-карта):[/B]
[LIST=1]
[*]Скачать [B]redbox-mini6-lakka-20261221.img.gz[/B] и проверить контрольную сумму ([B]sha256sum -c redbox-mini6-lakka-20261221.img.gz.sha256[/B])
[*]Записать как есть, без распаковки: Rufus/Etcher понимают .gz напрямую — или распаковать [B]gunzip redbox-mini6-lakka-20261221.img.gz[/B] и записать .img
[*]Ручной вариант: [B]gunzip -c redbox-mini6-lakka-20261221.img.gz > /dev/sdX[/B] (или dd от .img, как выше)
[*]Вставить в приставку, загрузиться: RetroArch стартует сразу, управление — ИК-пульт, USB-геймпад или клавиатура
[/LIST]

[B]Velvet OS (SD-карта):[/B]
[LIST=1]
[*]Скачать [B]redbox-mini6-velvet-20261224.img.gz[/B] и проверить контрольную сумму ([B]sha256sum -c redbox-mini6-velvet-20261224.img.gz.sha256[/B])
[*]Записать как есть, без распаковки: Rufus/Etcher понимают .gz напрямую — или распаковать [B]gunzip redbox-mini6-velvet-20261224.img.gz[/B] и записать .img
[*]Ручной вариант: [B]gunzip -c redbox-mini6-velvet-20261224.img.gz > /dev/sdX[/B] (или dd от .img, как выше)
[*]Вставить в приставку, загрузиться: Debian 13 trixie + XFCE (ядро 6.18.34, Wi-Fi XR819, Ethernet, ИК)
[/LIST]

[B]Android TV 1.2 (eMMC, через USB):[/B]
[LIST=1]
[*]Скачать .img.xz, проверить sha256 ([B]4ee39547…7235[/B]) и распаковать: [B]xz -d redbox-atv-1.2-20261208.img.xz[/B]
[*]Понадобится ПК с Windows и утилита [B]Phoenix USB Pro[/B] (или LiveSuit) + драйверы Allwinner USB
[*]Выключить приставку, запустить Phoenix USB Pro → выбрать .img → [B]зажать Recovery/Reset[/B] (утопленная кнопка в AV-разъёме) и подключить USB-кабель к ПК
[*]Ждать окончания прошивки (~2–3 мин), отпустить кнопку, перезагрузиться
[/LIST]
[COLOR=red][B]Внимание:[/B] прошивка полностью заменяет Android в eMMC, данные будут стёрты. Откат — прошивкой вашей оригинальной заводской прошивки тем же способом (сохраните её заранее).[/COLOR]

[SIZE=4][B]Важно[/B][/SIZE]
[LIST]
[*]Запись Linux на SD [B]не трогает[/B] Android в eMMC — откат возможен всегда
[*]Не прошивать OTA/прошивки от других приставок H6 (bootsplash другой, IR может отличаться)
[*]mpv-аппаратное декодирование — в Armbian-образах (minimal/LXQt) и в Velvet OS: [I]mpv --hwdec=v4l2request file.mkv[/I], конфиг уже в образе (/etc/mpv/mpv.conf). В LibreELEC аппаратное декодирование — в самом Kodi (CedarX), в Lakka отдельного mpv нет
[*]Android TV: после прошивки первый старт занимает 5–10 минут (оптимизация приложений) — это нормально
[*]CEC: если после выкл/вкл ТВ пульт перестал работать — перезагрузите приставку
[/LIST]

[SIZE=4][B]Исходники[/B][/SIZE]
DTS, скрипты сборки, btusb.ko, libbt-vendor.so и вся CI-автоматика: [URL]https://github.com/sergej19882906/redbox-mini6-armbian[/URL]
