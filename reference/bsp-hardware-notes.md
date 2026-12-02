# BSP-железо Redbox Mini 6: конкретные значения из нативных device tree

Источник: `sun50iw6p1-redbox6-a9-20250926.dts` (авторская A9, kernel 4.9.118, board `redbox-6-axpdummy`)
и `sun50iw6p1-petrelp1-velcom-20251124.dts` (заводской velcom/A1 Android 7.1, kernel 3.10.65).
Все числа декодированы напрямую из hex. Дата: 2026-12-02.

## 1. eMMC (sdc2 @ 0x04022000)

| Параметр | Значение |
|---|---|
| compatible | `allwinner,sunxi-mmc-v4p6x` |
| шина | 8 бит |
| max-frequency | 0x8f0d180 = **149 856 128 ≈ 150 МГц** |
| режимы | sd-highspeed, mmc-highspeed, **mmc-ddr-1_8v, mmc-hs200-1_8v, mmc-hs400-1_8v** |
| erase | cap-erase, mmc-high-capacity-erase-size |
| питание | vmmc = `vcc-emmcv`, vqmmc = `vcc-emmcvq18` (1.8 В на шине) |
| pinout | PC1 (DS), PC4 (CLK), PC5 (CMD), PC6–PC13 (D0–D7), PC14 (RST), muxsel 3, pull up, **drive 3 (40 мА)** |
| прочее | non-removable, power-save-mode, dis-signal-vol-sw |
| тюнинг | TM4: sm3_freq0=0x5000000, sm3_freq1=0x405, sm4_freq0=0x50000, sm4_freq1=0x408 |

SD-карта (sdc0 @ 0x04020000): 4 бита, max 0x2faf080 = **50 МГц**, cap-sd-highspeed,
cd-gpios = **PF6**, vmmc `vcc-sdcv`, vqmmc `vcc-sdcvq33` (3.3 В), ctl-spec-caps 0x80.
SDIO WiFi (sdc1 @ 0x04021000): 4 бита на **PG0–PG5**, max **150 МГц**, UHS SDR50/DDR50/SDR104,
delay-тюнинг для 52M-ddr4 / 104M / 208M.

## 2. CPU DVFS (A9-прошивка, opp_dvfs_table)

Четыре таблицы L0–L3 по бину кристалла (phandle 0xd8–0xdb, axi-divide 3, clock-latency 200 000 нс).
Таблица 0 (номинал):

| Частота | Напряжение |
|---|---|
| 480 МГц | 920 мВ |
| 720 МГц | 920 мВ |
| 816 МГц | 920 мВ |
| 888 МГц | 920 мВ |
| 1080 МГц | 980 мВ |
| 1320 МГц | 1040 мВ |
| **1488 МГц** | **1120 мВ** |

Таблица 1 — бин с пониженным напряжением (480 МГц @ 880 мВ, …). Максимальная
clock-frequency ядер = 0x4ead9a00 = 1.32 ГГц (номинал; 1488 МГц присутствует в OPP, но
заявленный максимум — 1.32 ГГц).

Заводское velcom-дерево (3.10.65): DVFS задан старым способом — `cpufreq_tbl` в узле cpu:
480 / 648 / 816 / 888 / 1080 / 1320 / 1488 / **1800 МГц** (напряжения — в sys_config,
в DT их нет; 1.8 ГГц в таблице, но фактически недостижим для этой платы).

## 3. GPU Mali-T720 (`arm,mali-t720`, `arm,mali-midgard`, @0x01800000)

Полная opp-пара `operating-points` (частота кГц, напряжение мкВ), одинаковая в обеих прошивках:

| Частота | Напряжение |
|---|---|
| 756 МГц | 1040 мВ |
| 624 МГц | 950 мВ |
| 576 МГц | 930 мВ |
| 540 МГц | 910 мВ |
| 504 МГц | 890 мВ |
| 456 МГц | 870 мВ |
| 432 МГц | 860 мВ |
| 420 МГц | 850 мВ |
| 408 МГц | 840 мВ |
| 384 МГц | 830 мВ |
| 360 МГц | 820 мВ |
| 336 МГц | 810 мВ |
| 312 / 264 / 216 МГц | 810 мВ |

`max_normal_level = 13` (уровни выше — «турбо»), dvfs/temp/scene ctrl включены,
independent_power = 0, gpu_idle = 0.

## 4. DRAM (node `allwinner,dram`)

Идентично в обеих прошивках:

- **dram_clk = 0x2a0 = 672 МГц, dram_type = 3 (DDR3)**, ZQ = 0x3b3bfb, ODT включён
- para1 = 0x30eb; MR0=0x1c70, MR1=0x40, MR2=0x18
- tpr0=0x48a192, tpr1=0x1b1a94b, tpr2=0x61043, tpr3=0x78787896, tpr12=0x1212, tpr13=0x2000

## 5. Распиновка / GPIO (то, что реально использовано на плате)

| Функция | Пин | Детали |
|---|---|---|
| Кнопка Power (gpio_power_key) | **PL6** | вход, active low |
| Светодиод standby (box_standby_led) | **PL7** | выход, active high (в velcom на загрузке гасится) |
| USB OTG VBUS drive (usbc0) | **PL5** | выход, active high |
| ИК-приёмник (s_cir0 @ 0x07040000) | **PL9** | mux 2, pull up, питание vcc-pl 3.3 В |
| Card-detect SD (sdc0) | **PF6** | вход |
| UART0 консоль | **PH0 (TX), PH1 (RX)** | mux 2, ttyS0, 115200 |
| UART1 Bluetooth | **PG6/PG7/PG8/PG9** (4-проводной, RTS/CTS) | `uart1_bt = 1` |
| SDIO WiFi | PG0–PG5 (sdc1) | UHS, drive 3 |
| eMMC | PC1, PC4–PC14 | drive 3 |
| AC200 (EPHY + аудиокодек) | I2C3 @ 0x10, PWM1 24 МГц | см. device-tree-map.md |
| velcom boot_init_gpio доп. | PL4 (выкл), PA3 (низк.), PH2 (выс.) | индикация при загрузке |

## 6. ИК-пульт (s_cir0, NEC-протокол, `ir_protocol_used = 0`)

A9-прошивка знает 9 пультов (пары key/addr): 0x4d/0x4040, 0x43/0xf608, 0x3d/0xfd02,
0x40/0xfe01, 0x41/0x9f00, 0x41/0xfe01, 0x0a/0xfd07, 0x12/0x00ff, + RC5 0x01/0x04.
velcom (2025-11) — только 0x4d/0x4040 (+0xff00 в отдельном узле).

## 7. USB

- usbc0: OTG-менеджер, `usb_port_type = 1` (host-ориентирован), VBUS-драйвер PL5,
  detect_mode 1, `usb_wakeup_suspend = 1`; UDC 0x05100000, EHCI0/OHCI0 0x05101000/0x05101400 — enabled
- usbc1/usbc2/usbc3: host_init_state = 1, свои EHCI/OHCI контроллеры — enabled

## 8. Звук

- **Аналоговый выход — через кодек AC200** (`allwinner,ac200_codec`, тот же чип, что и EPHY)
- daudio0 (I2S/PCM, PH0–PH4) — **disabled** (пины отданы UART0-консоли)
- daudio2 = HDMI TDM-звук (`allwinner,sunxi-tdmhdmi`) — enabled
- daudio3 @0x0508f000 — enabled (AHUB-маршрут)
- SPDIF (`allwinner,sunxi-spdif`, пины PH5–PH7) — enabled
- dmic — disabled

## 9. Что изменилось между заводской Android 7.1 и авторской A9

Железо (DRAM, eMMC, GPU, распиновка, IR PL9, USB, AC200) — **идентично**;
различия только в софт-части: DVFS переехал из cpufreq_tbl/sys_config в OPP-таблицы
с напряжениями и 4 бинами кристалла; добавлены таблицы тюнинга eMMC (TM4) и
расширенный список ИК-пультов. Это подтверждает: наша mainline-конфигурация
(1 ГБ DDR3-672, AC200 EPHY, HS400 eMMC) валидна для обеих прошивок.

## 10. Значение для mainline

- Our mainline DTB (sun50i-h6) не задаёт DRAM — тренируется U-Boot'ом (672 МГц DDR3 совпадает
  с тем, что Armbian ставит для 1 ГБ H6).
- CPU OPP: mainline использует таблицы sun50i-h6-cpu-opp (до 1.8 ГГц теоретически, но
  фактически работают те же точки 480–1488/1512 МГц; BSP подтверждает напряжения 920–1120 мВ).
- eMMC HS400 1.8 В поддерживается mainline sunxi-mmc — карточка работает на полной скорости.
- GPU: mainline panfrost не использует BSP-DVFS; частоты берёт из sun50i-h6-gpu-opp.
- GPIO-карта полезна для ручной отладки (консоль PH0/PH1, кнопка PL6, ИК PL9).
