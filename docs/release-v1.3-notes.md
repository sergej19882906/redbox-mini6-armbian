# Release v1.3 notes

[SIZE=5][B]Готовые образы для TV-приставки Redbox Mini 6 (v1) — релиз v1.3[/B][/SIZE]
[SIZE=3]Armbian 26.8 (minimal / LXQt) + LibreELEC + [B]Android TV[/B] — Allwinner H6, 1 ГБ RAM[/SIZE]

[SIZE=4][B]Что это[/B][/SIZE]
Полноценные альтернативные прошивки для операторской приставки [B]Redbox Mini 6 v1[/B] (A1/Velcom, клон Tanix TX6).
[LIST]
[*][B]Armbian / LibreELEC[/B] — пишутся на SD-карту (от 4 ГБ), родная Android-прошивка в eMMC не затрагивается
[*][B]Android TV[/B] — полная замена прошивки в eMMC через USB (настоящий Android TV с Leanback Launcher и GMS)
[/LIST]

[SIZE=4][B]Что нового в v1.3 (06.12.2026)[/B][/SIZE]
[LIST]
[*][B]Заработал Wi-Fi XR819 на Armbian[/B] (minimal, ядро 6.18.40): в DTB добавлен узел SDIO-функции (compatible = "xradio,xr819").
Разбор показал: драйвер xradio_wlan.ko и прошивки /lib/firmware/xr819/ уже были в ядре Armbian (прошивки байт-в-байт совпадают с BSP),
в modules.dep/alias записи есть — не хватало только узла в дереве устройств. wlan0 появляется сам: STA/AP, 2.4 ГГц b/g/n.
Честное предупреждение: XR819 — слабый чип (много потерь кадров у его прошивки), скорость и дальность средние. Это свойство железа, а не образа.
[*]Образ minimal v1.3 = v1.2 + новый DTB (больше ничего не менялось). В DTB также: 1 ГБ RAM, Ethernet AC200, USB-питание, светодиоды, кнопка.
[/LIST]

[SIZE=4][B]Что нового в v1.2 (05.12.2026)[/B][/SIZE]
[LIST]
[*][B]Исправлен LAN[/B] в DTB (x-powers,phy-address для AC200 EPHY) — Ethernet заработал на mainline-ядре
[*][B]Исправлено питание USB-портов[/B] (VBUS, gpio PL5) — USB заработал
[*][B]Прописаны светодиоды[/B]: PL4 — питание (белый, горит при работе), PL7 — standby (красный)
[*][B]Прописана физическая кнопка питания[/B] на корпусе (PL6, включение/выключение)
[*][B]Android TV 1.2 пересобран на базе оригинальной прошивки LC-X6PRO-4Gddr-20190819[/B] — той, что реально работает на этой приставке (предыдущая база Pendoo на некоторых боксах не стартовала)
[/LIST]

[SIZE=4][B]Состав релиза[/B][/SIZE]
[LIST]
[*][B]redbox-mini6-minimal-20261206.img.xz[/B] (359 МБ) — Armbian 26.8 минимальный сервер + [B]Wi-Fi XR819[/B] (v1.3)
[*][B]redbox-mini6-lxqt-20261205.img.xz[/B] (910 МБ) — Armbian 26.8 + рабочий стол [B]LXQt[/B] + mpv
[*][B]libreelec-redbox-mini6-20261205.img.xz[/B] (168 МБ) — LibreELEC 12.95 (Kodi)
[*][B]redbox-atv-1.2-20261204.img[/B] (1594 МБ) — [B]Android TV 9[/B] + root + USB Bluetooth
[*][B]mpv-v4l2req.tar.gz[/B] (18 МБ) — mpv с аппаратным декодированием отдельным архивом (для старых образов)
[/LIST]

[SIZE=4][B]Что внутри Android TV 1.2[/B][/SIZE]
[LIST]
[*]База: [B]оригинальная прошивка LC-X6PRO-4Gddr-20190819[/B] (Android 9) — заводская для этого железа, стартует гарантированно
[*][B]Root через Magisk v31.1[/B] (патченный boot, ramdisk с magiskinit)
[*][B]USB Bluetooth из коробки[/B]: модуль ядра btusb + libbt-vendor (USB-версия) — воткните любой донгл (CSR/Realtek/Broadcom), в настройках появится «Пульты и аксессуары»: геймпады, наушники, клавиатуры
[*][B]Ethernet работает из коробки[/B] (BSP-ядро)
[*][B]30 раскладок ИК-пультов[/B] (Redbox, TX6, T95, X96, H6, Pendoo и др.) + геймпады — работает почти любой пульт
[*][B]Projectivy Launcher 4.74[/B] предустановлен (лаунчер Android TV не тронут)
[*][B]147 свежих CA-сертификатов[/B] (2026) — Google Play и HTTPS работают
[*]Вычищен мусорный софт (debloat: OTAUpgrade_P, DragonAgingTV)
[*]ro.product.model=Redbox Mini 6, производитель Redbox
[*]GMS/Leanback/Katniss не тронуты — настоящий Android TV с Google Play
[/LIST]

[SIZE=4][B]Что внутри Linux-образов[/B][/SIZE]
[LIST]
[*]Ядро [B]6.18.40[/B] (mainline + патчи Armbian для sun50i-h6)
[*]Собственный DTB [B]sun50i-h6-redbox-mini6.dtb v1.2[/B]: 1 ГБ RAM, [B]Ethernet AC200[/B] (i2c3 @ 0x10, pwm1 24 МГц), USB VBUS, светодиоды, кнопка питания
[*]GPU Mali-T720 — [B]panfrost[/B] (рабочий стол ускоряется)
[*]Видеодекодер [B]cedrus[/B] (V4L2) + [B]mpv с hwdec=v4l2request, vo=gpu-next[/B] (FFmpeg 9.0.2 с патчами v4l2-request, libplacebo 7.387) — уже в образах
[*]Bluetooth — любой USB-донгл (btusb), из коробки
[/LIST]

[SIZE=4][B]Ограничения (mainline)[/B][/SIZE]
[LIST]
[*][B]Wi-Fi XR819[/B] — в mainline не поддерживается (xradio), работать не будет; LAN/USB — работают
[*][B]Перезагрузка[/B] — в mainline u-boot не работает (известная проблема); выключение/включение — работают
[*]LibreELEC/Armbian не трогают Android в eMMC — откат возможен всегда
[/LIST]

[SIZE=4][B]Скриншоты[/B][/SIZE]
[spoiler=Скриншоты / превью]
[IMG]https://github.com/sergej19882906/redbox-mini6-armbian/raw/main/docs/screenshots/preview-1-neofetch.png[/IMG]
[IMG]https://github.com/sergej19882906/redbox-mini6-armbian/raw/main/docs/screenshots/preview-2-boot.png[/IMG]
[IMG]https://github.com/sergej19882906/redbox-mini6-armbian/raw/main/docs/screenshots/preview-3-release.png[/IMG]
[/spoiler]

[SIZE=4][B]Скачать[/B][/SIZE]
[B]GitHub Releases — основной источник, всё в одном релизе v1.3:[/B]
[URL]https://github.com/sergej19882906/redbox-mini6-armbian/releases/tag/v1.3[/URL]
[LIST]
[*]redbox-atv-1.2-20261204.img — Android TV 1.2 (1594 МБ)
[*]redbox-mini6-minimal-20261206.img.xz — Armbian minimal + Wi-Fi (359 МБ)
[*]redbox-mini6-lxqt-20261205.img.xz — Armbian LXQt (910 МБ)
[*]libreelec-redbox-mini6-20261205.img.xz — LibreELEC (168 МБ)
[*]контрольные суммы *.sha256 рядом с каждым образом
[/LIST]

[B]Зеркало Яндекс.Диск — папка целиком:[/B] [URL=https://yadi.sk/d/QIc2IikOeLIFSQ]https://yadi.sk/d/QIc2IikOeLIFSQ[/URL]
[LIST]
[*][URL=https://yadi.sk/d/s7csN-JGT-kGGw]redbox-atv-1.2-20261204.img[/URL] — 1594 МБ (Android TV 1.2 + root + USB BT)
[*][URL=https://yadi.sk/i/VYcWDXa_8qvYhQ]redbox-atv-1.2-20261204.img.sha256.txt[/URL] — контрольная сумма ATV
[*][URL=https://yadi.sk/d/NCAsJW8kvRTFjg]redbox-mini6-minimal-20261206.img.xz[/URL] — 359 МБ (minimal/server + Wi-Fi XR819)
[*][URL=https://yadi.sk/i/OMaA41jSA95CiQ]redbox-mini6-minimal-20261206.sha256[/URL] — контрольная сумма
[*][URL=https://yadi.sk/i/IMkrSQYEv0nSEg]redbox-mini6-minimal-20261205.sha256[/URL] — контрольная сумма
[*][URL=https://yadi.sk/d/RROnBGOA1qs_OA]redbox-mini6-lxqt-20261205.img.xz[/URL] — 910 МБ (LXQt + mpv)
[*][URL=https://yadi.sk/d/-ULgdNNGHhKlfg]libreelec-redbox-mini6-20261205.img.xz[/URL] — 168 МБ (LibreELEC)
[/LIST]

[SIZE=4][B]Как записать[/B][/SIZE]
[B]Armbian / LibreELEC (SD-карта):[/B]
[LIST=1]
[*]Скачать .img.xz и проверить контрольную сумму ([B]sha256sum -c *.sha256[/B])
[*]Распаковать: [B]xz -d redbox-mini6-*.img.xz[/B]
[*]Записать на SD-карту (Rufus/Etcher/balenaEtcher — или [B]dd if=*.img of=/dev/sdX bs=4M status=progress[/B])
[*]Вставить в приставку, загрузиться (root, пароль задаётся при первом старте)
[/LIST]
Armbian рекомендует: [B]armbian-config[/B] → System → Swap → zram (обязательно на 1 ГБ RAM).

[B]Android TV 1.2 (eMMC, через USB):[/B]
[LIST=1]
[*]Скачать .img и проверить sha256: [B]a9d6ae3f9201a1050b8eb7b7f2040d0de9c0fd6079012c4e524f07ec0fe33a04[/B]
[*]Понадобится ПК с Windows и прошивочная утилита [B]Phoenix USB Pro[/B] (или LiveSuit) + драйверы Allwinner USB
[*]Выключить приставку, запустить Phoenix USB Pro → выбрать .img → [B]зажать Recovery/Reset[/B] (утопленная кнопка в AV-разъёме/отверстии) и подключить USB-кабель к ПК
[*]Ждать окончания прошивки (~2–3 мин), отпустить кнопку, перезагрузиться
[/LIST]
[COLOR=red][B]Внимание:[/B] прошивка полностью заменяет Android в eMMC, данные будут стёрты. Откат — прошивкой вашей оригинальной заводской прошивки тем же способом (сохраните её заранее).[/COLOR]

[SIZE=4][B]Важно[/B][/SIZE]
[LIST]
[*]Запись Linux на SD [B]не трогает[/B] Android в eMMC — откат возможен всегда
[*]Не прошивать OTA/прошивки от других приставок H6 (bootsplash другой, IR может отличаться)
[*]mpv-аппаратное декодирование: [I]mpv --hwdec=v4l2request file.mkv[/I] или конфиг уже в образе (/etc/mpv/mpv.conf)
[*]Android TV: после прошивки первый старт занимает 5–10 минут (оптимизация приложений) — это нормально
[/LIST]

[SIZE=4][B]Исходники[/B][/SIZE]
DTS, скрипты сборки, btusb.ko, libbt-vendor.so и вся CI-автоматика: [URL]https://github.com/sergej19882906/redbox-mini6-armbian[/URL]
