import struct, sys, os
sys.path.insert(0, 'magroot')
import awimg as A

orig = 'pendoo_unpacked/ATV_PendooX6_2.1.19.img'
dst = sys.argv[1] if len(sys.argv) > 1 else 'redbox-atv-1.0-20261203.img'

mo, fo = A.read_image(orig)
get = lambda n: next(x for x in fo if x['filename'].endswith(n))
sysf, vsys, sunxi = get('system.fex'), get('Vsystem.fex'), get('sunxi.fex')

new_sys = open('system_new.fex', 'rb').read()
new_sunxi = open('sunxi_new.fex', 'rb').read()
assert len(new_sunxi) <= sunxi['stored_length'], 'sunxi does not fit into its slot'

new_orig_len = len(new_sys)
pad8 = (-new_orig_len) % 8
new_stored = new_orig_len + pad8
sys_off = sysf['offset']
new_vsys_off = (sys_off + new_stored + 511) // 512 * 512
delta = new_vsys_off - vsys['offset']
total_new = os.path.getsize(orig) + delta

# checksum: sum of u32 LE words of system_new.fex (padded to 4), mod 2^32
# chunked to keep memory low
chk = 0
CH = 1 << 26
n = len(new_sys) // 4 * 4
for i in range(0, n, CH):
    e = min(i + CH, n)
    cnt = (e - i) // 4
    chk = (chk + sum(struct.unpack_from('<%dI' % cnt, new_sys, i))) & 0xFFFFFFFF
rest = new_sys[n:]
if rest:
    rest += b'\0' * (4 - len(rest))
    chk = (chk + struct.unpack('<I', rest)[0]) & 0xFFFFFFFF
print('checksum Vsystem: %08x' % chk)

# --- prefix: orig[0:sys_off] with patches ---
prefix = bytearray(open(orig, 'rb').read(sys_off))

# main header image_size (offset 24)
struct.pack_into('<I', prefix, 24, total_new)

# patch sunxi.fex header (stored & original_length = len(new_sunxi))
s_hdr = 1024 + [i for i, x in enumerate(fo) if x['filename'].endswith('sunxi.fex')][0] * 1024
struct.pack_into('<I', prefix, s_hdr + 292, len(new_sunxi))
struct.pack_into('<I', prefix, s_hdr + 300, len(new_sunxi))
# replace sunxi data + 0xCD filler up to next file offset
next_off = min(x['offset'] for x in fo if x['offset'] > sunxi['offset'])
assert sunxi['offset'] + len(new_sunxi) <= next_off
prefix[sunxi['offset']:next_off] = new_sunxi + b'\xcd' * (next_off - sunxi['offset'] - len(new_sunxi))

# patch system.fex header
y_hdr = 1024 + [i for i, x in enumerate(fo) if x['filename'].endswith('system.fex')][0] * 1024
struct.pack_into('<I', prefix, y_hdr + 292, new_stored)
struct.pack_into('<I', prefix, y_hdr + 300, new_orig_len)

with open(dst, 'wb') as out:
    out.write(prefix)                                  # headers + everything before system.fex
    out.write(new_sys)                                 # new sparse system
    out.write(b'\xcd' * pad8)                          # align8 pad
    out.write(b'\xcd' * (new_vsys_off - sys_off - new_stored))  # 0xCD filler to 512 boundary
    out.write(struct.pack('<I', chk) + b'\0' * 12)     # new Vsystem.fex
    with open(orig, 'rb') as f:                        # tail shifted by delta
        f.seek(vsys['offset'] + 16)
        while True:
            b = f.read(1 << 24)
            if not b:
                break
            out.write(b)

sz = os.path.getsize(dst)
print('dst:', dst, 'size:', sz, 'expect:', total_new, 'OK' if sz == total_new else 'MISMATCH')
print('delta:', delta, 'new_vsys_off:', new_vsys_off, 'sunxi stored:', len(new_sunxi))
