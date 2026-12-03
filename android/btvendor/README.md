# libbt-vendor.so — USB Bluetooth vendor library (Android 9)

Vendor-библиотека (`libbt-vendor.so`) для USB Bluetooth-свистков на базе
`liangxiaoju/libbt-usb` (порт hciattach/hci из BlueZ в формат vendor-lib AOSP).
Работает в паре с `android/btusb/btusb.ko` (btusb для ядра 4.9.118).

## Как это работает

Всеwinner H6 ATV-прошивка (ATV_PendooX6_2.1.19) содержит HIDL-стек Bluetooth:

```
Bluetooth.apk
  → android.hardware.bluetooth@1.0-service        (/vendor/bin/hw)
    → android.hardware.bluetooth@1.0-impl.so      (/vendor/lib/hw)
      → dlopen(одна из libbt-*.so) + dlsym(BLUETOOTH_VENDOR_LIB_INTERFACE)
```

impl динамически выбирает vendor-библиотеку по свойству
`persist.vendor.overlay.bluetooth.support`; кандидаты:
`libbt-broadcom.so`, `libbt-qualcomm.so`, `libbt-realtek.so`,
`libbt-vendor.so`, `libbt-xradio.so`. В прошивке есть только broadcom/
realtek/xradio — все три UART (H4) для combo-чипов. В боксе нет встроенного
BT-чипа, поэтому **все пять имён заменены байтами нашего USB-библа**:
какой бы кандидат ни выбрал impl, он получит нашу библиотеку.

`Type = hci` в `bt_vendor.conf` → `hw_config()` возвращает 0 без каких-либо
UART-манипуляций; `userial_vendor_open()` открывает
`socket(AF_BLUETOOTH, SOCK_RAW, BTPROTO_HCI)`, биндит на `hci0`
(создаётся btusb.ko при подключении USB-свистка) с `HCI_CHANNEL_RAW`,
полученный fd (H4-совместимый поток) отдаётся impl'у на все каналы
(`fd_array[CH_MAX] = fd`, retval = 1).

## Сборка (воспроизводимая)

```bash
# Android NDK r21e
ndk-build NDK_PROJECT_PATH=. APP_BUILD_SCRIPT=jni/Android.mk \
          NDK_APPLICATION_MK=jni/Application.mk
# результат: libs/armeabi-v7a/libbt-vendor.so
```

- `APP_ABI = armeabi-v7a`, `APP_PLATFORM = android-28` (пользовательский
  уровень прошивки 32-битный armeabi-v7a, Android 9).
- Зависимости: только `liblog` (NEEDED: libdl, liblog, libc, libm).
- Шимы вместо недоступных заголовков AOSP: `jni/utils/Log.h`
  (ALOG* → `__android_log_print`), `jni/cutils/properties.h` (пустой —
  `property_get/set` в коде libbt-usb не вызываются).
- `vnd_buildcfg.h` сгенерирован из `vnd_generic.txt` (gen-buildcfg.sh);
  `BLUETOOTH_UART_DEVICE_PORT` не используется при `Type = hci`.
- Путь конфига вкомпилирован: `-DVENDOR_LIB_CONF_FILE="/vendor/etc/bluetooth/bt_vendor.conf"`.
- Патч исходника: `conf.c` — добавлен `#include <stdio.h>` (FILE/fclose
  без прототипов при сборке clang).

## Проверки артефакта

| Проверка | Результат |
|---|---|
| `BLUETOOTH_VENDOR_LIB_INTERFACE` экспортирован (OBJECT, 16 Б) | ✅ |
| NEEDED только системные (libdl/liblog/libc/libm) | ✅ |
| Строка `/vendor/etc/bluetooth/bt_vendor.conf` в .rodata | ✅ |
| socket/bind/setsockopt/ioctl импортированы | ✅ |
| `file` → ELF 32-bit ARM EABI5, for Android 28, stripped | ✅ |
| sha256 | см. `libbt-vendor.so.sha256` |

## Интеграция в vendor-раздел

Через debugfs на raw-образе vendor (sp2raw из vendor.fex):

- `lib/libbt-broadcom.so`, `libbt-realtek.so`, `libbt-xradio.so` — заменены
  байтами нашего .so;
- `lib/libbt-vendor.so`, `libbt-qualcomm.so` — добавлены (те же байты);
- `etc/bluetooth/bt_vendor.conf` — заменён (`HCIDevice = 0`, `Type = hci`);
- режимы `0100644` (debugfs `sif X mode 33188` — десятичный вид с битами типа);
- `e2fsck -fy` — чисто; sparse-кодирование (50 чанков) → roundtrip OK.

Сборщик образа: `android/tools/assemble_atv3.py` (REPL включает
`vendor.fex → vendor_new.fex`). Итоговый образ — `redbox-atv-1.1-20261203.img`,
все проверки заголовка/регионов зелёные.

## Итоговая цепочка на устройстве

1. USB-свисток → btusb.ko (insmod по `sys.boot_completed=1`,
   `/system/etc/init/btusb.rc`) → `hci0`.
2. Bluetooth service → HIDL impl → dlopen(libbt-*.so) → наша библиотека.
3. `bt_vendor.conf` (`HCIDevice = 0`, `Type = hci`) → HCI raw socket на hci0.
4. fd → H4Protocol в impl → стандартный Bluetooth UI («Пульты и аксессуары»).

Требование: у процесса сервиса должна быть CAP_NET_ADMIN (raw HCI-сокет) —
в прошивке сервис уже имеет NET_ADMIN; SELinux permissive.
