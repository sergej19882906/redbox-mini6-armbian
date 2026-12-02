# Утилиты конвейера пересборки Android (H6 BSP)

Дата: 2026-12-03 (Минск). Проверено round-trip'ом на vendor-разделе Pendoo ATV 2.1.19.

## `sp2raw.py` — sparse → raw (Allwinner-вариант Android sparse)

Формат: заголовок 28 Б `<IHHHHIIII>` (magic 0xED26FF3A, ver, ver, fhsz=28, chsz=12,
blk_sz, total_blks, total_chunks, cksum); чанк-заголовок 12 Б `<HHII>`
(тип u16, резерв u16, nblk u32, total_size u32 **включая заголовок**).
Типы: 0xCAC1 RAW, 0xCAC2 FILL (4 байта на блок), 0xCAC3 DONT_CARE (нули), 0xCAC4 CRC32 (skip).
Использование: `python3 sp2raw.py system.fex system_raw.img`

## `sparse_enc.py` — raw → sparse (обратное преобразование, написано нами)

Zero/одинаковые 4-байтовые области кодируются как FILL, остальное — RAW чанки по 8192 блоков.
Использование: `python3 sparse_enc.py system_new_raw.img system_new.fex`

## Перепаковка .img (IMAGEWTY)

`/tmp/mega/awtool/allwinner_imagewty.py` (клон ChrisHughes/allwinner-image-tool) — распаковка,
`/tmp/mega/magroot/awimg.py` (well0nez/magcubic-root) — замена разделов + пересчёт
V-файлов (4-байтовая сумма u32 LE слов файла, выровненного по 4; `Vsystem.fex` → `system.fex`).

## Проверено

- `pd/vendor.fex` → raw → sparse → raw: побайтовое совпадение (round-trip OK).
- Багфикс: FILL-чанк в sp2raw должен разворачиваться в `nblk*blk_sz` байт, а не `4*nblk`.
