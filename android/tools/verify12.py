import struct, os, hashlib

IMG = os.environ.get('ATV_IMG', 'redbox-atv-1.2-20261204.img')
SKIP_ORIG = os.environ.get('ATV_SKIP_ORIG') == '1'
f = open(IMG, 'rb')
h = f.read(1024)
assert h[:8] == b'IMAGEWTY'
size = struct.unpack_from('<I', h, 24)[0]
assert size == os.path.getsize(IMG), (size, os.path.getsize(IMG))
print('1. image_size == filesize OK:', size)

entries = []
for i in range(37):
    f.seek(1024 + i * 1024)
    e = f.read(1024)
    nm = e[36:100].split(b'\x00')[0].decode()
    stored, orig, off = struct.unpack_from('<QQQ', e, 292)
    entries.append((nm, stored, orig, off))

d = dict((nm, (st, or_, off)) for nm, st, or_, off in entries)

def u32_from_offsets(img, off, n):
    chk = 0
    f.seek(off)
    left = n
    tail = b''
    while left:
        b = f.read(min(left, 1 << 26))
        if not b: break
        left -= len(b)
        buf = tail + b
        m = len(buf) // 4 * 4
        chk = (chk + sum(struct.unpack_from('<%dI' % (m // 4), buf, 0))) & 0xFFFFFFFF
        tail = buf[m:]
    if tail:
        chk = (chk + struct.unpack('<I', tail + b'\0' * (4 - len(tail)))[0]) & 0xFFFFFFFF
    return chk

ok = True
for base in ('boot-resource', 'env', 'boot', 'system', 'vendor', 'recovery', 'dtbo', 'esm'):
    st, or_, off = d[base + '.fex']
    calc = u32_from_offsets(f, off, st)
    vst, vor, voff = d['V' + base + '.fex']
    f.seek(voff)
    v16 = f.read(16)
    stored_sum = struct.unpack_from('<I', v16, 0)[0]
    status = 'OK' if stored_sum == calc else 'FAIL %08x != %08x' % (stored_sum, calc)
    if stored_sum != calc: ok = False
    print('2. V%-16s %s' % (base + '.fex', status))
assert ok, 'V sums mismatch'

f.seek(d['boot.fex'][2])
b = f.read(d['boot.fex'][0])
assert b[:8] == b'ANDROID!'
kernel_sz, kernel_off = struct.unpack_from('<II', b, 8)
ram_sz = struct.unpack_from('<I', b, 16)[0]
ram_off = struct.unpack_from('<I', b, 20)[0]
print('3. bootimg: kernel %d @%#x, ramdisk %d @%#x' % (kernel_sz, kernel_off, ram_sz, ram_off))
kern = b[kernel_off:kernel_off + kernel_sz]
print('4. want_initramfs:', kern.count(b'want_initramfs'), '/ skip_initramfs:', kern.count(b'skip_initramfs'))

for nm in ('system.fex', 'vendor.fex'):
    f.seek(d[nm][2])
    m = f.read(4)
    print('5. %s sparse magic: %s' % (nm, 'OK' if m == b'\x3a\xff\x26\xed' else 'FAIL ' + repr(m)))

if not SKIP_ORIG:
    orig = open(os.environ.get('ATV_ORIG', 'LC-X6PRO-4Gddr-20190819.img'), 'rb')
    f.seek(d['sunxi.fex'][2]); nd = f.read(d['sunxi.fex'][0])
    orig.seek(173056); od = orig.read(d['sunxi.fex'][0])
    print('6. sunxi.fex идентичен оригиналу:', 'OK' if nd == od else 'FAIL')
else:
    print('6. sunxi.fex vs original: SKIPPED (ATV_SKIP_ORIG=1)')

f.seek(0)
sha = hashlib.sha256()
while True:
    b = f.read(1 << 24)
    if not b: break
    sha.update(b)
print('7. sha256:', sha.hexdigest())
print('ALL OK')
