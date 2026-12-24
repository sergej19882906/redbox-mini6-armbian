# Images for the Redbox Mini 6 (v1) TV box

Ready-made images for the **Redbox Mini 6 (v1)** — the A1/Velcom (Belarus) operator set-top box
based on **Allwinner H6**, a hardware clone of the Tanix TX6. **1 GB RAM** variant.

- **Linux** (Armbian / LibreELEC) — to SD card, Android in eMMC is left untouched
- **Android TV** — full eMMC firmware replacement via USB (root, USB Bluetooth)

All images are built in GitHub Actions; each one embeds our own DTB
`sun50i-h6-redbox-mini6.dtb` (1 GB RAM + Ethernet AC200).

🇷🇺 [Русская версия](README.md)

## Image variants

| Image | Contents | Size (compressed) |
|---|---|---|
| `redbox-mini6-minimal-*.img.xz` | Armbian 26.8, minimal server, kernel 6.18.40 + **mpv with hardware decoding** (v4l2-request) + **Wi-Fi XR819** (v1.4, reboot fix) | ~426 MB |
| `redbox-mini6-lxqt-*.img.xz` | Same + **LXQt** desktop + Wi-Fi XR819 (v1.4, reboot fix) | ~920 MB |
| `libreelec-redbox-mini6-*.img.xz` | LibreELEC 12.95 (Kodi), tanix-tx6 device + **built-in Wi-Fi XR819** (xradio driver built for LE kernel 7.3.4). Ethernet/CEC/IR/USB — yes | ~168 MB |
| `redbox-atv-1.2-*.img.xz` | **Android TV 9** (base LC-X6PRO-4Gddr-20190819) + **Magisk root** + **USB Bluetooth** (btusb.ko + libbt-vendor) + **Wi-Fi XR819** (xradio modules + firmware + HAL autostart already in the image) + 30 remote layouts + Projectivy Launcher (run `xz -d` before flashing) | ~800 MB |
| `redbox-mini6-lakka-*.img.gz` | **Lakka 6.1** (RetroArch, retro console): official Tanix TX6 image + our DTB (1 GB RAM, Ethernet AC200, IR) + **Wi-Fi XR819** (driver built for Lakka kernel 6.18.7, embedded in SYSTEM — verify on hardware). Flash as is (.gz → gunzip or Rufus) | ~900 MB |
| `redbox-mini6-velvet-*.img.gz` | **Velvet OS** (Debian 13 trixie, XFCE, kernel 6.18.34): Tanix TX6 u-boot + our DTB (mem=1024M) + **Wi-Fi XR819** + **cedrus decoder and mpv with hardware decoding** (hwdec=v4l2request, vo=gpu-next). Ethernet/IR/USB — yes. Flash as is (.gz → gunzip or Rufus) | ~1753 MB |

Android TV is flashed to **eMMC** (via Phoenix USB Pro / LiveSuit on a Windows PC),
wiping the stock firmware. Details — in the [v1.2 release](https://github.com/sergej19882906/redbox-mini6-armbian/releases/tag/v1.2).

Armbian is built from [armbian/build](https://github.com/armbian/build), tag `v26.8.0-trunk.424`,
kernel pinned to `KERNELBRANCH=tag:v6.18.40`; the AC200 driver is contained in Armbian patches.
LibreELEC — from [LibreELEC/LibreELEC.tv](https://github.com/LibreELEC/LibreELEC.tv), tag `12.95.1`.

## Download

**[Release v1.4 — Linux + Android TV](https://github.com/sergej19882906/redbox-mini6-armbian/releases/tag/v1.4)**:
- `redbox-mini6-minimal-20261206.img.xz` (426 MB) + `.sha256` — minimal server + **Wi-Fi XR819**, sha256 `827abf38…97c`
- `redbox-mini6-lxqt-20261210.img.xz` (920 MB) + `.sha256` — LXQt + mpv + **Wi-Fi XR819**, sha256 `eb1b15a1…c02`
- `libreelec-redbox-mini6-20261224.img.xz` (168 MB) + `.sha256` — LibreELEC (Kodi) + **Wi-Fi XR819 built in** (driver built for LE kernel 7.3.4), sha256 `b9baf9b7…9a1`
- `redbox-atv-1.2-20261208.img.xz` (800 MB) + `.sha256` — Android TV 9 (unpack before flashing), **Wi-Fi XR819 in image** (full xradio stack: modules, firmware, HAL autostart), sha256 `4ee39547…235`
- `redbox-mini6-lakka-*.img.gz` (~900 MB) + `.sha256` — **Lakka 6.1 (RetroArch)**: official TX6 image + Redbox DTB (1 GB RAM, Ethernet, IR) + **Wi-Fi XR819 built in** (module built for Lakka kernel 6.18.7, firmware in /usr/lib/firmware/xr819 — verify on hardware)
- `redbox-mini6-velvet-20261224.img.gz` (1753 MB) + `.sha256` — **Velvet OS (Debian 13 trixie, XFCE)**: Tanix TX6 u-boot + Redbox DTB (mem=1024M) + **Wi-Fi XR819 built in** (module built for image kernel 6.18.34) + **cedrus + mpv (hwdec=v4l2request)**, sha256 `a4c97a43…6b37`

The headline of v1.4: **reboot fixed** — the Ethernet driver `dwmac-sun8i` is built as a module
(`CONFIG_DWMAC_SUN8I=m`) and is unloaded before reboot (in v1.3 reboot did not work).
All Linux images = v1.3 bases + reboot fix. Previous builds — in [release v1.3](https://github.com/sergej19882906/redbox-mini6-armbian/releases/tag/v1.3).

## Flashing to SD card

```bash
bash scripts/verify-release.sh redbox-mini6-minimal-20261206.img.xz   # verify checksum (or a whole folder of images)
xz -d redbox-mini6-*.img.xz
sudo dd if=redbox-mini6-minimal-*.img of=/dev/sdX bs=4M status=progress
```

(or Rufus/Etcher — unpack `.xz` first)

**Android TV 1.2 (eMMC via USB):**

1. Download `.img.xz`, verify sha256 and **unpack**: `xz -d redbox-atv-1.2-*.img.xz`
2. Windows PC + **Phoenix USB Pro** (or LiveSuit) + Allwinner USB drivers
3. Power off the box → select the `.img` → **hold Recovery/Reset** (recessed button) → plug the USB cable into the PC
4. Flashing takes ~2–3 min; eMMC is fully wiped. Rollback — flash your box's original factory firmware the same way (back it up beforehand)
5. First boot — 5–10 minutes (app optimization)

## Mirrors

- **Yandex.Disk**: https://yadi.sk/d/QIc2IikOeLIFSQ (whole folder)

## What works

- **Wi-Fi** XR819 — from the kernel (`xradio`); an SDIO function node was added to the DTB — `wlan0` appears automatically (STA/AP, 2.4 GHz b/g/n)
- **Reboot** — works in v1.4 (Ethernet driver `dwmac-sun8i` as a module, `CONFIG_DWMAC_SUN8I=m`)
- **IR receiver** — the `r_ir` node is enabled in the DTB (map `rc-tanix-tx5max`); check: `apt install ir-keytable && ir-keytable -t` (press remote buttons, scancodes appear in the console); if remote buttons don't match — switch the map (`ir-keytable -w /etc/rc_keymaps/<map>.toml -s rc0`)
- **HDMI-CEC** — supported by the mainline kernel via `dw-hdmi-cec` (the DesignWare HDMI in H6 does CEC; `CONFIG_DRM_DW_HDMI_CEC=m` is already enabled in the Armbian config, the cec clock is in the DTB). Check in Armbian: `apt install cec-utils && echo 'on 0' | cec-client -s -d 1`. In LibreELEC — enabled in Kodi by default. Caveat: after TV off/on, CEC may come back only after a box reboot (known H6 HW CEC quirk); the images ship a udev rule + first-run hook that re-init the adapter automatically
- **Bluetooth** — any USB dongle (`btusb`) works out of the box in Armbian and LibreELEC; in Android TV — btusb.ko + libbt-vendor ("Remotes & accessories")
- **Ethernet** (EMAC + AC200 ePHY) — in all images, including Android TV (DTB i2c3 @ 0x10, pwm1 24 MHz)
- **Video/audio** in LibreELEC — hardware (CedarX, Kodi decodes itself); in Armbian and Velvet OS — **mpv + v4l2-request** (cedrus, `vo=gpu-next`)
- **Android TV**: Leanback Launcher + Projectivy, ATV GMS, fresh CA certificates, root (Magisk)

## Post-install setup (Armbian)

- Login `root` / password is set at first boot
- **Automatic at first boot** (baked into the image, `scripts/inject-first-run.sh`):
  zram swap (mandatory with 1 GB RAM), HDMI-CEC re-init, IR map `rc-tanix-tx5max` applied
- Manual zram fallback: `armbian-config` → System → Swap → **zram**
- DTB swap: `/boot/armbianEnv.txt` → `fdtfile=` line

## ⚠️ About A1 boxes

- The stock A1 firmware (h6-velcom-20220711) is stored in eMMC; flashing an image **to SD card** does not touch it
- Never install OTA updates from other operators' firmwares

## Hardware testing

Found something on real hardware? Open an issue via the **«Тест на железе»** template.
Closed-as-completed test reports get the `hw-confirmed` label and land in the auto-generated
[HW test matrix](docs/hw-matrix.md).

## Repository files

- `dts/sun50i-h6-redbox-mini6.dts` — Device Tree source (Tanix TX6 base): 1 GB RAM + Ethernet AC200
- `dtb/sun50i-h6-redbox-mini6.dtb` — compiled DTB (25 KB)
- `android/btusb/` — btusb.ko kernel module for the BSP kernel 4.9.118 (composite btusb+btintel+btbcm+btrtl) + build script
- `android/btvendor/` — libbt-vendor.so (USB BT vendor library for the Android HIDL stack) + ndk project
- `android/tools/` — ATV image builders (IMAGEWTY), Magisk-boot, sparse utilities
- `android/cacerts-2026/` — 147 fresh CA certificates
- `reference/ir-keylayouts/` — 25 IR remote layouts
- `wifi/xradio/` — XR819 BSP driver snapshot, firmware and built `xradio_wlan.ko` (6.18.40-current-sunxi64)
- `checksums/` — checksums of published images
- `scripts/inject-dtb.sh` — DTB injection into a built Armbian image
- `scripts/inject-le-dtb.sh` — DTB injection into a LibreELEC image
- `scripts/inject-first-run.sh` — bakes zram/CEC/IR first-run automation into an Armbian image
- `scripts/verify-release.sh` — verify downloaded images against sha256 (sidecar files or `checksums/`)

## Licenses

Own code — [MIT](LICENSE); third-party components (XR819 driver, firmware, Android TV base,
Magisk, Projectivy, etc.) — under their own licenses, origin of each — [NOTICE.md](NOTICE.md).
- `.github/workflows/armbian.yml` — image builds in GitHub Actions (manually via Run workflow, called from other workflows, or on push; the gate skips variants already on the target release)
- `.github/workflows/release.yml` — tag release: pushing a `v*` tag → draft release with auto-notes + auto-build of minimal/lxqt/LibreELEC and asset attachment; publishing the release triggers the mirror
- `.github/workflows/deliver-images.yml` — reusable asset delivery to a release (copying from another release or from build artifacts) with sha256 verification
- `.github/workflows/check.yml` — fast checks: py_compile, shellcheck, YAML validation + DTS guard (dts/ recompilation vs dtb/) + smoke tests (sha256 of modules, firmware presence, verify-release.sh behavior)
- `.github/workflows/hw-confirm.yml` — labels completed hardware-test issues `hw-confirmed` and regenerates `docs/hw-matrix.md`
- `.github/workflows/nightly.yml` — nightly minimal image build (build smoke test, artifacts only, no release attach)
- `.github/workflows/changelog.yml` — regenerates `CHANGELOG.md` from GitHub releases
- `.github/workflows/pages.yml` — regenerates the download page `docs/index.html` (GitHub Pages)
- `.github/workflows/yandex-mirror.yml` — auto-mirroring of the latest release assets to Yandex.Disk (on release publish, manually, or on push of the workflow file) + cleanup of stale files

## How to rebuild

Detailed checklist of input files and steps — [REBUILDING.md](REBUILDING.md)
(Linux — everything is in the repo; Android TV — tools in `android/tools/` + 4 external input files).

1. **GitHub Actions**: *Actions* tab → *Armbian + LibreELEC for Redbox Mini 6 (v1)* → **Run workflow**;
   ready `.img.xz` files appear in the run's **Artifacts**
2. **Locally**: same commands as in the workflow; a build takes 1–3 hours

## Building the DTB from source

```bash
git clone --depth=1 --filter=blob:none --sparse https://github.com/torvalds/linux
cd linux && git sparse-checkout set arch/arm64/boot/dts/allwinner include/dt-bindings
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
  -I arch/arm64/boot/dts/allwinner -I include \
  ../dts/sun50i-h6-redbox-mini6.dts -o /tmp/rb6-pre.dts
dtc -I dts -O dtb -o sun50i-h6-redbox-mini6.dtb /tmp/rb6-pre.dts
```
