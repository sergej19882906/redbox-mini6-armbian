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

## Ключевая находка

В Armbian-образе (ядро `6.18.40-current-sunxi64`)
**модуль `xradio_wlan.ko` и прошивки уже присутствуют**:

- `/lib/modules/6.18.40-current-sunxi64/kernel/drivers/net/wireless/xradio/xradio_wlan.ko`
  (205 144 Б, vermagic совпадает, metadata `author=XRadioTech` — тот же драйвер,
  что и fifteenhex-порт; 185/185 функций совпадают с нашей сборкой);
- `/lib/firmware/xr819/{boot,fw,sdd}_xr819.bin` — **байт-в-байт идентичны**
  BSP-прошивкам (все 3 sha256 совпадают с блобами из Android-прошивки);
- `modules.dep` / `modules.alias` уже содержат запись драйвера и
  SDIO-алиас `sdio:c*v0020d2281*`.

Единственное, чего не хватало для работы Wi-Fi — **узла SDIO-функции в DTB**
(драйвер привязывается по `compatible = "xradio,xr819"`). Поэтому для образа
v1.3 достаточно нового DTB — модуль и прошивки из образа не трогаем.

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

## Установка

**В образе v1.3 (`redbox-mini6-minimal-20261206`) всё уже интегрировано** —
только DTB обновлён; модуль и прошивки берутся из самого образа.

Если нужно добавить Wi-Fi в более старый образ v1.2/v1.0 вручную:

```bash
# 1. DTB (в /boot/dtb/allwinner/ и /usr/lib/linux-image-*/allwinner/)
sudo cp sun50i-h6-redbox-mini6.dtb /boot/dtb/allwinner/
sudo cp sun50i-h6-redbox-mini6.dtb /usr/lib/linux-image-*/allwinner/

# 2. модуль — только если отсутствует (в v1.2 уже есть):
#    /lib/modules/6.18.40-current-sunxi64/kernel/drivers/net/wireless/xradio/
#    + прошивки /lib/firmware/xr819/ (в v1.2 уже есть)

# 3. перезагрузка
sudo reboot
# затем: ip link  → должен появиться wlan0 (STA/AP/dual через mac80211)
```

## Ограничения чипа

XR819 по качеству firmware заметно уступает современным чипам: только
2.4 ГГц b/g/n, у прошивки много ошибок FCS (потери кадров),пропускная способность и дальность
средние. Это свойство железа, а не драйвера — BSP-драйвер ведёт себя так же.

[fifteenhex/xradio]: https://github.com/fifteenhex/xradio
[7noemo/xradio-openwrt]: https://github.com/7noemo/xradio-openwrt

## Сборка под Lakka 6.1 (ядро 6.18.7)

Модуль `xradio_wlan.ko` в этом каталоге собран под Armbian (6.18.40-current-sunxi64) —
в Lakka **не загрузится** (не совпадёт vermagic). Сборка под Lakka автоматизирована:

- `scripts/lakka-kernel.conf` — эталонный конфиг ядра, извлечён из `CONFIG_IKCONFIG`
  работающего ядра 6.18.7 официального TX6-образа (CFG80211/MAC80211 = модули,
  MODVERSIONS и MODULE_SIG выключены);
- `scripts/build-lakka-wifi.sh` — полный конвейер: распаковка SYSTEM из boot-FAT,
  сборка ядра 6.18.7 (kernel.org) + модуля fifteenhex/xradio, сверка vermagic с
  модулями из SYSTEM, установка модуля и прошивок, depmod, пересборка squashfs
  (zstd, block 1M), замена SYSTEM и SYSTEM.MD5 в образе;
- CI: `.github/workflows/lakka.yml` (шаг «Build XR819 Wi-Fi module and patch SYSTEM»).

## Сборка под Velvet OS (Debian 13 trixie, ядро 6.18.34)

Velvet-образ (`scripts/build-velvet.sh` + `.github/workflows/velvet.yml`) собирает ядро
из исходников (версия определяется по rootfs upstream-образа) с конфигом, извлечённым
из boot-раздела, и затем модуль fifteenhex/xradio против этого ядра. Модуль
`xradio_wlan.ko` ставится в `/lib/modules/<ver>/kernel/drivers/net/wireless/xradio/`,
прошивки — в `/lib/firmware/xr819/`, затем `depmod -b`. Vermagic сверяется с
референсным модулем из rootfs — расхождение прерывает сборку.
