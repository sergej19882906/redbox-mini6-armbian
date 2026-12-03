# Магипатч boot.fex по образцу assets/boot_patch.sh из Magisk v31.1
# Случай: legacy SAR (Android 9), boot без ramdisk, ramdisk создаётся с нуля.
# Ядро патчится skip_initramfs -> want_initramfs (LEGACYSAR).
import struct, lzma, gzip, hashlib, io, os, sys

PAGE = 2048
BOOT_IN = 'pd/boot.fex'
BOOT_OUT = 'boot_magisk.fex'
APKDIR = 'magisk_ext/lib/armeabi-v7a'

# ---------- 1. kernel: LEGACYSAR hexpatch ----------
boot = open(BOOT_IN, 'rb').read()
hdr = bytearray(boot[:PAGE])
(ksize, kaddr, rdsize, rdaddr, secsize, secaddr,
 tags, psize, dtsize, unused) = struct.unpack_from('<10I', hdr, 8)
assert boot[:8] == b'ANDROID!' and psize == PAGE and ksize > 0
print('orig: kernel %d ramdisk %d dt %d' % (ksize, rdsize, dtsize))

kernel = bytearray(boot[PAGE:PAGE + ksize])
OLD, NEW = b'skip_initramfs\x00', b'want_initramfs\x00'
n = kernel.count(OLD)
assert n == 1, 'skip_initramfs occurrences: %d' % n
kernel[kernel.find(OLD):kernel.find(OLD) + len(OLD)] = NEW
print('kernel hexpatch: skip_initramfs -> want_initramfs OK')

# ---------- 2. magisk binaries ----------
magiskinit = open(APKDIR + '/libmagiskinit.so', 'rb').read()
magisk = open(APKDIR + '/libmagisk.so', 'rb').read()
initld = open(APKDIR + '/libinit-ld.so', 'rb').read()
magisk_xz = lzma.compress(magisk, format=lzma.FORMAT_XZ, preset=9 | lzma.PRESET_EXTREME)
initld_xz = lzma.compress(initld, format=lzma.FORMAT_XZ, preset=9 | lzma.PRESET_EXTREME)

config = b'KEEPVERITY=false\nKEEPFORCEENCRYPT=false\nRECOVERYMODE=false\nVENDORBOOT=false\nPREINITDEVICE=UDISK\n'

# ---------- 3. cpio (newc) ----------
def cpio_entry(name, mode, data=b'', typ=b''):
    nlink = 2 if typ == b'dir' else 1
    fields = [
        0,            # ino
        mode,         # mode
        0, 0,         # uid, gid
        nlink, 0,     # nlink, mtime
        len(data),    # filesize
        0, 0,         # devmajor, devminor
        0, 0,         # rdevmajor, rdevminor
        len(name) + 1,  # namesize
        0,            # check
    ]
    hdr_s = b'070701' + b''.join(b'%08X' % f for f in fields)
    nb = name.encode() + b'\x00'
    out = hdr_s + nb + b'\x00' * ((4 - len(hdr_s + nb) % 4) % 4)
    out += data + b'\x00' * ((4 - len(data) % 4) % 4)
    return out

cpio = b''
cpio += cpio_entry('overlay.d', 0o40750, typ=b'dir')
cpio += cpio_entry('overlay.d/sbin', 0o40750, typ=b'dir')
cpio += cpio_entry('init', 0o100750, magiskinit)
cpio += cpio_entry('overlay.d/sbin/magisk.xz', 0o100644, magisk_xz)
cpio += cpio_entry('overlay.d/sbin/init-ld.xz', 0o100644, initld_xz)
cpio += cpio_entry('.backup', 0o000000, typ=b'dir')
cpio += cpio_entry('.backup/.magisk', 0o000000, config)
cpio += cpio_entry('TRAILER!!!', 0o000000)
rd = gzip.compress(cpio, 9, mtime=0)
print('ramdisk: cpio %d -> gzip %d' % (len(cpio), len(rd)))

# ---------- 4. новый boot header ----------
def align_up(v, a):
    return (v + a - 1) // a * a

new_rd_off = PAGE + align_up(len(kernel), PAGE)
new_size = new_rd_off + len(rd)
struct.pack_into('<I', hdr, 8 + 2 * 4, len(rd))      # ramdisk_size
# id[8] = sha1(kernel + second)
sha = hashlib.sha1(bytes(kernel)).digest()
hdr[576:576 + 20] = sha[:20]
out = bytes(hdr) + bytes(kernel) + b'\x00' * (new_rd_off - PAGE - len(kernel)) + rd
out += b'\x00' * (align_up(len(out), PAGE) - len(out))
open(BOOT_OUT, 'wb').write(out)
print('new boot: %s %d bytes (ramdisk at 0x%X, size %d)' % (BOOT_OUT, len(out), new_rd_off, len(rd)))

# ---------- 5. самопроверка ----------
c = open(BOOT_OUT, 'rb').read()
h2 = c[:PAGE]
f2 = struct.unpack_from('<10I', h2, 8)
assert f2[2] == len(rd), 'ramdisk_size mismatch'
k2 = c[PAGE:PAGE + f2[0]]
assert k2.count(NEW) == 1 and k2.count(OLD) == 0
rd2 = gzip.decompress(c[new_rd_off:new_rd_off + f2[2]])
assert rd2 == cpio
assert b'PREINITDEVICE=UDISK' in rd2
print('BOOT PATCH SELF-CHECK OK: kernel patched, ramdisk intact, config present')
