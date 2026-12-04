# Сборка IMAGEWTY на базе LC-X6PRO-4Gddr-20190819.img с заменой boot/system/vendor.
# Геометрия LC (проверено разбором оригинала): заголовок 1024 Б, записи i по 1024 Б
# с 1024+i*1024 (имя @36, stored @292, orig @300, offset @308), данные с 38912,
# stored=align8, гэпы/хвост 0xCD, V*.fex = 16 Б (u32 LE суммы + 12 нулей), image_size @24.
import struct, sys, os

ORIG = 'LC-X6PRO-4Gddr-20190819.img'
REPL = {
    'boot.fex':   'boot_magisk_lc.fex',
    'system.fex': 'system_new_lc.fex',
    'vendor.fex': 'vendor_new_lc.fex',
}
DST = sys.argv[1] if len(sys.argv) > 1 else 'redbox-atv-1.2-20261204.img'

src = open(ORIG, 'rb')
header = src.read(1024)
assert header[:8] == b'IMAGEWTY'

fo = []
for i in range(37):
    src.seek(1024 + i * 1024)
    e = src.read(1024)
    name = e[36:100].split(b'\x00')[0].decode()
    stored, orig, off = struct.unpack_from('<QQQ', e, 292)
    fo.append({'filename': name, 'stored_length': stored,
               'original_length': orig, 'offset': off})

names = [x['filename'].split('\\')[-1] for x in fo]
print('записей:', len(fo), 'первая:', names[0], 'последняя:', names[-1])
assert names[0] == 'sys_config.fex' and names[-1] == 'Vesm.fex', names[-1]
assert fo[0]['offset'] == 38912, fo[0]['offset']

HEADER_END = 1024 + len(fo) * 1024

def align(v, a):
    return (v + a - 1) // a * a

def u32sum(path):
    chk = 0
    tail = b''
    with open(path, 'rb') as f:
        while True:
            b = f.read(1 << 26)
            if not b:
                break
            buf = tail + b
            n = len(buf) // 4 * 4
            chk = (chk + sum(struct.unpack_from('<%dI' % (n // 4), buf, 0))) & 0xFFFFFFFF
            tail = buf[n:]
    if tail:
        chk = (chk + struct.unpack('<I', tail + b'\0' * (4 - len(tail)))[0]) & 0xFFFFFFFF
    return chk

# контроль: разбор оригинала согласован с размером файла
assert align(fo[-1]['offset'] + fo[-1]['stored_length'], 512) <= os.path.getsize(ORIG)
for x in fo[:5]:
    assert x['stored_length'] == align(x['original_length'], 16), x['filename']

for n, path in REPL.items():
    assert n in names, n
    x = fo[names.index(n)]
    x['_new'] = path
    x['_new_len'] = os.path.getsize(path)
    x['_new_stored'] = align(x['_new_len'], 16)

vfix = {}
for n in REPL:
    vn = 'V' + n
    if vn in names:
        vfix[names.index(vn)] = (n, u32sum(REPL[n]))

# раскладка: offset = оригинальный + накопленный сдвиг
shift = 0
for x in fo:
    x['_off'] = x['offset'] + shift
    if '_new' in x:
        new_end = align(x['offset'] + x['_new_stored'], 512)
        old_end = align(x['offset'] + x['stored_length'], 512)
        shift += new_end - old_end
total = align(fo[-1]['_off'] + fo[-1].get('_new_stored', fo[-1]['stored_length']), 512)
print('новый размер образа:', total, '(сдвиг хвоста +%d)' % shift)

with open(DST, 'wb') as out:
    src.seek(0)
    out.write(src.read(HEADER_END))            # главный заголовок + записи
    for i, x in enumerate(fo):
        nm = x['filename'].split('\\')[-1]
        if i == 0:
            gap_start = HEADER_END
        else:
            gap_start = fo[i - 1]['_off'] + fo[i - 1].get('_new_stored', fo[i - 1]['stored_length'])
        gap = x['_off'] - gap_start
        assert gap >= 0, (nm, gap)
        if gap:
            out.write(b'\xcd' * gap)
        if '_new' in x:
            with open(x['_new'], 'rb') as nf:
                while True:
                    b = nf.read(1 << 24)
                    if not b:
                        break
                    out.write(b)
            pad = x['_new_stored'] - x['_new_len']
            if pad:
                out.write(b'\x00' * pad)
        else:
            src.seek(x['offset'])
            remaining = x['stored_length']
            while remaining:
                b = src.read(min(remaining, 1 << 24))
                out.write(b)
                remaining -= len(b)
        if i in vfix:
            nm2, chk = vfix[i]
            src.seek(x['offset'])
            v16 = src.read(16)
            assert len(v16) == 16
            out.seek(out.tell() - 16)
            out.write(struct.pack('<I', chk) + v16[4:])
            print('  V%s -> %08x' % (nm2, chk))
    tail = total - out.tell()
    if tail > 0:
        out.write(b'\xcd' * tail)

with open(DST, 'r+b') as out:
    for i, x in enumerate(fo):
        pos = 1024 + i * 1024
        stored = x.get('_new_stored', x['stored_length'])
        olen = x.get('_new_len', x['original_length'])
        out.seek(pos + 292); out.write(struct.pack('<QQQ', stored, olen, x['_off']))
    out.seek(24); out.write(struct.pack('<I', total))

sz = os.path.getsize(DST)
print('размер:', sz, 'OK' if sz == total else 'MISMATCH')
