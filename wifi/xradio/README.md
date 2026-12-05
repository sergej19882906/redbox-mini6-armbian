# XR819 Wi-Fi для Redbox Mini 6 (mainline-порт BSP-драйвера)

XR819 — SDIO Wi-Fi чип 2.4 ГГц b/g/n (наследник ST-Ericsson CW1200), в mainline
ядер Linux отсутствует. В BSP-прошивках Android работает через приватный драйвер
Allwinner (см. `reference/xr819-bsp/`), который на mainline собрать нельзя.

## Решение

Взят mainline-порт **[fifteenhex/xradio]** — драйвер на стандартном mac80211,
активно поддерживается и адаптирован до ядер 6.17+. Используется коммит
`3ce657ae533e2213f6fda2297da1598fa11d7a03` — тот же, что и в проверенном
OpenWrt-пакете [7noemo/xradio-openwrt] (сборка против ядра 6.18 подтверждена
автором пакета).

## Артефакты

| Файл | Что это |
|------|---------|
| `xradio_wlan.ko` | модуль для ядра `6.18.40-current-sunxi64` (Armbian v1.2) |
| `xradio_wlan.ko.sha256` | контрольная сумма модуля |
| `firmware/boot_xr819.bin` | загрузчик прошивки (BSP) |
| `firmware/fw_xr819.bin` | основная прошивка (BSP) |
| `firmware/sdd_xr819.bin` | SDD-калибровочные данные (BSP) |
| `build.sh` | воспроизводимая сборка модуля |

sha256 модуля: `efbd19304c5b4ea6a237ead9b8990a3f5a0e4774c7a897eab1f9127a57efaf48`

## Верификация (ядро из Armbian v1.2, 6.18.40-current-sunxi64)

- vermagic: `6.18.40-current-sunxi64 SMP preempt mod_unload aarch64` — точное совпадение
- `CONFIG_MODVERSIONS` не установлен → раздел `__versions` не требуется
- 130/130 импортируемых символов разрешаются:
  - 98 — ядро (проверено по kallsyms + `__ksymtab_strings` Image)
  - 26 — `mac80211.ko` (модуль в образе)
  - 6 — `cfg80211.ko` (модуль в образе)

## DTB

В `dts/sun50i-h6-redbox-mini6.dts` добавлен узел SDIO-функции:

```dts
&mmc1 {
    xr819: sdio_wifi@1 {
        reg = <1>;
        compatible = "xradio,xr819";
    };
};
```

Драйвер привязывается к SDIO-функции по строке `compatible` (`sdio.c:138`).
Шина и разводка питания уже описаны в `sun50i-h6-tanix.dtsi`: `&mmc1` +
`wifi_pwrseq` (WL_REG_ON = PM3, клок 32k от RTC). Host-wake драйвером не
используется. Собранный DTB — `dtb/sun50i-h6-redbox-mini6.dtb`
(25 760 Б, sha256 `ca63329fadb72d0351516381a16d56deba8e328fc332234e10313454af417670`).

## Установка на устройство (Armbian v1.2 с root)

```bash
# 1. DTB (в /boot/dtb или boot/dtb/<ver> по раскладке образа)
sudo cp sun50i-h6-redbox-mini6.dtb /boot/dtb/allwinner/  # или как смонтировано

# 2. модуль
sudo install -D -m 0644 xradio_wlan.ko \
    /lib/modules/6.18.40-current-sunxi64/updates/drivers/net/wireless/xradio/xradio_wlan.ko
sudo depmod -a

# 3. прошивки
sudo install -d -m 0755 /lib/firmware/xr819
sudo install -m 0644 firmware/*.bin /lib/firmware/xr819/

# 4. перезагрузка
sudo reboot
# затем: ip link  → должен появиться wlan0 (STA/AP/dual через mac80211)
```

## Ограничения чипа

XR819 по качеству firmware заметно уступает современным чипам: только
2.4 ГГц b/g/n, у прошивки много ошибок FCS (потери кадров),пропускная способность и дальность
средние. Это свойство железа, а не драйвера — BSP-драйвер ведёт себя так же.

[fifteenhex/xradio]: https://github.com/fifteenhex/xradio
[7noemo/xradio-openwrt]: https://github.com/7noemo/xradio-openwrt
