# Обновление CA-сертификатов в Android-сборке (фикс «устаревшие сертификаты»)

Дата: 2026-12-03 (Минск). Проблема с 4PDA: в Android 9 сборках (T95MAX/Pendoo 2.1.19,
авторская TX6 20250926) хранилище корневых сертификатов от ~2019 — часть корней истекла,
новых (Google GTS и др.) нет → HTTPS в приложениях (Play, YouTube, браузер, IPTV-ресурсы)
падает с ошибкой сертификата.

## Проверено по обеим прошивкам (ident store)

`/system/etc/security/cacerts`: **137 корней, 19 истекших** (на 03.12.2026):
DST Root CA X3 (2021), AddTrust External CA (2020), Baltimore CyberTrust (12.05.2025),
Cybertrust Global (2021), GlobalSign R2 (2021), GeoTrust Global (2022), Visa eCommerce (2022),
QuoVadis (2021), Sonera Class2 (2021), Staat der Nederlanden ×2, E-Tugra (2023),
TÜRKTRUST H5 (2023), Hongkong Post (2023), Deutsche Telekom CA2 (2019), Class 2 Primary CA (2019) и др.

Критичное **отсутствие**: корней **Google Trust Services (GTS Root R1–R4)** —
с 2022+ фронтенды Google (gms, Play, YouTube) отдают цепочки GTS; **Amazon Root CA** есть,
ISRG Root X1 (Let's Encrypt) есть.

## Решение

Пакет `android/cacerts-2026/` — **147 корней** из текущего AOSP
(platform/system/ca-certificates, main). Состав: GTS Root R1–R4, ISRG Root X1 и X2,
Amazon Root CA 1–4, GlobalSign R1/R3/R4/R5/R6, актуальные Entrust/DigiCert/Let's Encrypt и т.д.
Исключены 2 уже истекших в самом AOSP: `3ad48a91.0` (Baltimore, 05.2025), `bf64f35b.0` (Entrust, 27.11.2026).
Формат идентичен Android 9 (PEM, имя `<subject_hash_old>.0`) — полная совместимость.

## Как применяется

1. **В нашей пересборке** — на этапе модификации system: очистить
   `/system/etc/security/cacerts/*` и положить 147 файлов из этого каталога
   (права 0644, owner root:root, контекст `u:object_r:system_security_cacerts_file:s0`).
2. **На живой прошивке** (если root уже есть): 
   ```
   adb root && adb remount
   adb shell rm /system/etc/security/cacerts/*
   adb push cacerts-2026/. /system/etc/security/cacerts/
   adb shell chmod 644 /system/etc/security/cacerts/*
   adb shell chown root:root /system/etc/security/cacerts/*
   adb shell restorecon /system/etc/security/cacerts/*
   adb reboot
   ```
   (SELinux у прошивок permissive — restorecon формальность.)
3. Проверка на устройстве: время/дата корректны (иначе всё равно будет ошибка),
   затем открыть `https://youtube.com` в браузере бокса.

Примечание: приложения с собственным пином/встроенными сертификатами (некоторые IPTV)
это не чинит — но стандартный TrustStore (Conscrypt) будет актуален до ~2040 г.
