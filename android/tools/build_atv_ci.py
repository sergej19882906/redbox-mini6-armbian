#!/usr/bin/env python3
# ATV CI pipeline (no root): extract fex -> sp2raw -> debugfs patch -> sparse -> assemble -> verify.
# Используется .github/workflows/atv.yml. Аргументы:
#   build_atv_ci.py <LC-X6PRO-....img> <workdir> <out.img>
import os, struct, subprocess, sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TOOLS)          # android/
IMG = sys.argv[1]
WORK = sys.argv[2]
OUT = sys.argv[3]
STAGE = os.path.join(WORK, 'staging')
os.makedirs(WORK, exist_ok=True)

def run(cmd, cwd=None):
    print('+', ' '.join(cmd) if isinstance(cmd, list) else cmd)
    subprocess.run(cmd, cwd=cwd, check=True, shell=isinstance(cmd, str))

# 1. extract fex из IMAGEWTY
unp = os.path.join(WORK, 'unpacked')
os.makedirs(unp, exist_ok=True)
with open(IMG, 'rb') as src:
    h = src.read(1024)
    assert h[:8] == b'IMAGEWTY'
    n = (os.path.getsize(IMG), )
    fo = []
    i = 0
    while True:
        src.seek(1024 + i * 1024)
        e = src.read(1024)
        if len(e) < 1024 or e[36:100].split(b'\x00')[0] == b'':
            break
        name = e[36:100].split(b'\x00')[0].decode('ascii', 'ignore')
        if not name or not all(32 <= ord(c) < 127 for c in name):
            break
        stored, orig, off = struct.unpack_from('<QQQ', e, 292)
        if off >= os.path.getsize(IMG) or stored > os.path.getsize(IMG):
            break
        fo.append((name, stored, orig, off))
        i += 1
    for name, stored, orig, off in fo:
        src.seek(off)
        with open(os.path.join(unp, name.split('\\')[-1]), 'wb') as f:
            f.write(src.read(stored))
print('extracted', len(fo), 'fex files')

# 2. sparse -> raw
sysr = os.path.join(WORK, 'system_raw.img')
venr = os.path.join(WORK, 'vendor_raw.img')
run(['python3', TOOLS + '/sp2raw.py', os.path.join(unp, 'system.fex'), sysr])
run(['python3', TOOLS + '/sp2raw.py', os.path.join(unp, 'vendor.fex'), venr])

# 3. debugfs-патч (no-root) — инлайн, как в ручной сборке
def dbg(img, cmds):
    cf = os.path.join(WORK, 'cmds.txt')
    with open(cf, 'w') as f:
        f.write('\n'.join(cmds) + '\n')
    subprocess.run(['debugfs', '-w', '-f', cf, img], check=True, capture_output=True)

def stat(img, path):
    return subprocess.run(['debugfs', '-R', 'stat ' + path, img], capture_output=True, text=True).stdout

def exists(img, path):
    return 'not found' not in stat(img, path).lower()

def isdir(img, path):
    return 'directory' in stat(img, path).lower()

def ls_r(img, path):
    out = subprocess.run(['debugfs', '-R', 'ls -p -r ' + path, img], capture_output=True, text=True).stdout
    return [path.rstrip('/') + '/' + l.split('/')[5] for l in out.splitlines() if len(l.split('/')) >= 6]

def rm_tree(img, path):
    if not exists(img, path):
        return False
    ents = ls_r(img, path)
    cmds = ['rm ' + f for f in ents if not isdir(img, f)]
    cmds += ['rmdir ' + d for d in sorted([f for f in ents if isdir(img, f)], key=lambda x: -x.count('/'))]
    cmds.append('rmdir ' + path)
    dbg(img, cmds)
    return True

def put_apk(img, apk, dest):
    pkg = os.path.basename(dest)
    dbg(img, ['mkdir %s/%s' % (dest, pkg),
              'write %s %s/%s/%s.apk' % (apk, dest, pkg, pkg),
              'sif %s/%s/%s.apk mode 0100644' % (dest, pkg, pkg),
              'sif %s/%s/%s.apk uid 0' % (dest, pkg, pkg),
              'sif %s/%s/%s.apk gid 0' % (dest, pkg, pkg)])
    print('+ APK', os.path.basename(apk), '->', dest)

# APK из манифеста
for line in open(TOOLS + '/atv_components.env'):
    line = line.strip()
    if not line or line.startswith('#') or line.startswith('FALLBACK_'):
        continue
    parts = line.split('|')
    if len(parts) < 4:
        continue
    name, dest = parts[0], parts[3]
    apk = os.path.join(STAGE, name + '.apk')
    if os.path.exists(apk) and os.path.getsize(apk) > 1000:
        put_apk(sysr, apk, dest)
    else:
        print('- skip', name, '(no apk)')

# keylayouts
kl_dir = os.path.join(REPO, 'keylayouts-extra')
for kl in sorted(os.listdir(kl_dir)):
    if kl.endswith('.kl'):
        dbg(sysr, ['write %s/%s /system/usr/keylayout/%s' % (kl_dir, kl, kl),
                   'sif /system/usr/keylayout/%s mode 0100644' % kl])
        print('+ keylayout', kl)

# build.prop: privacy + версия
bp = subprocess.run(['debugfs', '-R', 'cat /system/build.prop', sysr], capture_output=True, text=True).stdout
import datetime
newprop = bp + open(TOOLS + '/privacy.prop').read() + \
    'ro.redbox.atv.version=1.3\nro.redbox.build.date=%s\n' % datetime.date.today().strftime('%Y%m%d')
bpf = os.path.join(WORK, 'build.prop.new')
open(bpf, 'w').write(newprop)
dbg(sysr, ['rm /system/build.prop', 'write %s /system/build.prop' % bpf,
          'sif /system/build.prop mode 0100644', 'sif /system/build.prop uid 0', 'sif /system/build.prop gid 0'])
print('+ build.prop (privacy + 1.3)')

# debloat по именам каталогов (как в 1.2) + cleanup.list
for p in ('/system/app/OTAUpgrade_P', '/system/app/DragonAgingTV'):
    if rm_tree(sysr, p):
        print('- debloat', p)
for line in open(TOOLS + '/cleanup.list'):
    p = line.strip()
    if p and not p.startswith('#'):
        if rm_tree(sysr, '/system/' + p):
            print('- cleanup /system/' + p)

# kernel modules: prebuilt btusb.ko из репо + автозагрузка
btko = os.path.join(REPO, 'btusb/btusb.ko')
if os.path.exists(btko):
    open(os.path.join(WORK, 'btusb.rc'), 'w').write('on post-fs\n    insmod /system/lib/modules/btusb.ko\n')
    dbg(sysr, ['mkdir /system/lib/modules',
               'write %s /system/lib/modules/btusb.ko' % btko,
               'sif /system/lib/modules/btusb.ko mode 0100644',
               'sif /system/lib/modules/btusb.ko uid 0',
               'sif /system/lib/modules/btusb.ko gid 0',
               'write %s /system/etc/init/btusb.rc' % os.path.join(WORK, 'btusb.rc')])
    print('+ module btusb.ko + init/btusb.rc')

# vendor: libbt-vendor
out = subprocess.run(['debugfs', '-R', 'ls -p /vendor/lib', venr], capture_output=True, text=True).stdout
bt = os.path.join(REPO, 'btvendor/libbt-vendor.so')
for l in [x.split('/')[5] for x in out.splitlines() if 'libbt' in x]:
    dbg(venr, ['rm /vendor/lib/' + l, 'write %s /vendor/lib/%s' % (bt, l),
               'sif /vendor/lib/%s mode 0100755' % l, 'sif /vendor/lib/%s uid 0' % l, 'sif /vendor/lib/%s gid 0' % l])
    print('+ vendor libbt:', l)
dbg(venr, ['write %s /vendor/etc/bluetooth/bt_vendor.conf' % os.path.join(REPO, 'btvendor/bt_vendor.conf')])

# 4. raw -> sparse
run(['python3', TOOLS + '/sparse_enc.py', sysr, os.path.join(WORK, 'system_new_lc.fex')])
run(['python3', TOOLS + '/sparse_enc.py', venr, os.path.join(WORK, 'vendor_new_lc.fex')])

# 5. magisk boot
pd = os.path.join(WORK, 'pd')
os.makedirs(pd, exist_ok=True)
subprocess.run(['cp', os.path.join(unp, 'boot.fex'), os.path.join(pd, 'boot.fex')], check=True)
# make_magisk_boot.py ждёт magisk_ext/lib/armeabi-v7a в cwd — ищем в WORK или рядом
for cand in (os.path.join(WORK, 'magisk_ext'), os.path.join(os.path.dirname(WORK), 'magisk_ext'), 'magisk_ext'):
    if os.path.isdir(os.path.join(cand, 'lib/armeabi-v7a')):
        if os.path.abspath(cand) != os.path.join(WORK, 'magisk_ext'):
            subprocess.run(['cp', '-r', cand, os.path.join(WORK, 'magisk_ext')], check=True)
        break
run(['python3', TOOLS + '/make_magisk_boot.py'], cwd=WORK)
subprocess.run(['cp', os.path.join(WORK, 'boot_magisk.fex'), os.path.join(WORK, 'boot_magisk_lc.fex')], check=True)

# 6. assemble (assemble_lc.py ждёт ORIG-имя в cwd)
link = os.path.join(WORK, 'LC-X6PRO-4Gddr-20190819.img')
if not os.path.exists(link):
    os.symlink(os.path.abspath(IMG), link)
run(['python3', TOOLS + '/assemble_lc.py', os.path.basename(OUT)], cwd=WORK)

# 7. verify
env = dict(os.environ, ATV_IMG=os.path.join(WORK, OUT) if not os.path.isabs(OUT) else OUT, ATV_SKIP_ORIG='1')
subprocess.run(['python3', TOOLS + '/verify12.py'], cwd=WORK, env=env, check=True)
print('ATV CI BUILD OK:', OUT)
