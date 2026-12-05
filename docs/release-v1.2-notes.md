# Redbox Mini 6 v1.2 — Armbian / LibreELEC / Android TV

Все образы с кастомным DTB для Redbox Mini 6 v1 (Allwinner H6, 1 ГБ RAM):
исправлен LAN (`x-powers,phy-address` для AC200 EPHY), питание USB
(VBUS PL5 — регулятор в DTB), светодиоды (PL4 — питание/белый,
PL7 — standby/красный) и кнопка питания на корпусе (PL6).

## Android TV 1.2 (redbox-atv-1.2-20261204.img) — НАЧИНАЙТЕ С НЕГО

Полноценный Android TV на базе оригинальной прошивки LC-X6PRO-4Gddr-20190819
(реально рабочей на этом боксе), Android 9, SAR:

- **Root через Magisk v31.1** (ramdisk с magiskinit, патч ядра skip_initramfs→want_initramfs)
- **Bluetooth по USB**: btusb.ko (ядро 4.9.118) + автозагрузка + USB-версия libbt-vendor.so в vendor — работает с любым классическим USB BT-донглом; в настройках появится «Пульты и аксессуары»
- **Ethernet работает из коробки** (BSP-ядро)
- 147 свежих корневых CA-сертификатов (вместо 139 устаревших)
- 30 раскладок IR-пультов + геймпады (sunxi-ir, customer_ir_*)
- Projectivy Launcher v4.74 предустановлен; лаунчер Android TV не тронут
- Деблот: удалены OTAUpgrade_P и DragonAgingTV
- build.prop: ro.product.model=Redbox Mini 6, производитель Redbox
- GMS/Leanback/Katniss не тронуты — настоящий Android TV с Google Play

## Armbian 26.8 (минимальный и LXQt)

- ядро 6.18.40, DTB v1.2, mpv 0.42 + FFmpeg с v4l2-request (аппаратное декодирование H.264/HEVC/VP8/MPEG2)
- minimal — серверный, LXQt — десктоп с mpv

## LibreELEC

- LE 12.95.1 с тем же DTB v1.2: работает LAN, USB, светодиоды, кнопка
- ограничение mainline: перезагрузка не работает (mainline u-boot), Wi-Fi xr819 не поддерживается

## Установка

Прошивать через PhoenixCard / PhoenixSuit / LiveSuit (образ .img для microSD).
ATV-образ шьётся так же, как оригинальная прошивка.

sha256 — в файлах *.sha256.txt рядом с образами.
