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

## Обновление 2026-12-03: пересборка ATV-образа Pendoo (system grew)

`replace` в awimg.py работает только в пределах исходного слота файла. Новый
system.fex (918 078 564 Б против 905 602 384 у оригинала) в слот не влезает,
поэтому сборка идёт скриптом `assemble_atv.py` (в этом каталоге):

1. Prefix (всё до system.fex) копируется из оригинала байт-в-байт; в нём патчатся:
   - `image_size` в главном заголовке (offset 24) = новый размер образа;
   - заголовок `sunxi.fex` (stored/original_length, поля на +292/+300 от начала
     1024-байтного file header);
   - заголовок `system.fex` (stored = align8(len), original_length = len);
   - данные sunxi.fex на месте + заполнитель 0xCD до следующего файла.
2. Данные system.fex пишутся по исходному смещению, паддинг до 512-границы — 0xCD.
3. `Vsystem.fex` (16 Б: 4-байтовая сумма u32 LE + 12 нулей) пересчитывается.
4. Хвост оригинала (от старого Vsystem+16 до EOF) копируется как есть — он
   сдвигается на delta = new_vsys_off − old_vsys_off.
5. Offset-поля (file header +308) Vsystem и всех последующих файлов += delta.

## Фактическая геометрия IMAGEWTY у Pendoo ATV 2.1.19 (проверено diff'ом repack)

- Смещения данных файлов выровнены по 512; хранимая длина stored = align8(len).
- Промежутки (align-хвосты слота и хвост образа) заполнены байтами 0xCD.
- Хвосты 1024-байтных file header'ов (с +384 до конца) заполнены 0xFF.
- `V*.fex` — ровно 16 Б (4 Б суммы + 12 нулей); для sunxi.fex (DTB) V-файла нет.
- image_size в главном заголовке равен полному размеру файла образа.

## Проверено на финальном образе

- Round-trip system: raw → sparse (sparse_enc.py, FILL-серии рвутся при смене
  значения заполнения — багфикс 2026-12-03) → raw: побайтовое совпадение.
- 35 из 37 файлов образа побайтно идентичны оригиналу; sunxi/system — заменены.
- Vsystem checksum совпадает с пересчитанной; image_size == размеру файла.
