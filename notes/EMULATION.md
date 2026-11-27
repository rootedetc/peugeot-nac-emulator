# Emulation guide — NAC Wave 4 44.07.33.32 on this Mac (2026-11-22)

> Historical headless boot guide (serial-only QEMU boots). The current
> interactive visible emulator is documented in `HANDOFF.md`,
> `notes/REALTIME-EMU.md` and `nac-exploit-lab (private)`.

## What works (verified in this session)
- `qemu-system-arm -M sabrelite` (Homebrew QEMU 11.1.3, TCG) boots the **real firmware**:
  - shell boot: `tools/qemu_drive.py` → kernel 3.10.53 → initramfs loads mmc modules → eMMC ext4 rootfs → `init=/bin/sh` root shell (`boot2.log`, `boot-demo.log`)
  - **full-system boot: `tools/qemu_fullboot.py`** → systemd 204 boots all OVIP services (D-Bus, persistence, LUC, audio, HMI with crash-recovery loops as expected without real CAN/display HW) — 2.8 MB serial log in `firmware/w4-44.07.33.32/emulator/boot-full.log`
  - device model preconditions verified in-guest: `insmod usbserial.ko` / `pl2303.ko` → registered + Live.
- Images: `firmware/w4-44.07.33.32/emulator/images/` (zImage, kernel.bin+config, DTBs, earlyaudio initramfs, rootfs-sd.img) built by `tools/qemu_prep.py` from the decrypted SWL.
- Gotchas: SD card appears as `/dev/mmcblk3` (QEMU `sd-bus` = usdhc4 @0x0219c000); `CONFIG_MMC_SDHCI_ESDHC_IMX=m` so boot must go through the stock initramfs; feed serial input char-by-char (UART FIFO drops fast input).

## QEMU on Mac: UTM vs CLI
- **UTM** (getutm.app) is the usual Mac GUI for QEMU, but its ARM guests use the `virt` machine which *has* a framebuffer display. The NAC needs `sabrelite` (i.MX6), and **QEMU does not emulate the i.MX6 display controller (IPU/GPU)** — so even in UTM you get a black window; the UI comes out over the serial console. That's why the community (mxtpasontop/psa_NAC-emulator, kapiszon53) all demo headless.
- To *see* the NAC touchscreen UI in emulation, capture frames **guest-side**: run the HMI with Qt `-platform offscreen` + Mesa softpipe (software GLES) and read back the EGL/framebuffer as PNG inside the guest — `psa_NAC-emulator`'s render probe does exactly this and verified an 800×480 frame through the firmware's own Qt 5.5 GL engine (their `docs/VALIDATION.md`). Their tooling is Windows-oriented (downloads win qemu), but the guest guest script approach ports: boot our images, inject a diagnostic initramfs (`prepare_ui.py`), start `UIFwkMasterProcess -platform offscreen`, dump PNGs out over the serial/socket channel.

## Testing patches safely in emulation (before the car)
1. Boot full system (`tools/qemu_fullboot.py`) or shell (`qemu_drive.py`) with `snapshot=on` (writes never persist).
2. To test modified files: boot with `snapshot=off` on a **copy** of `rootfs-sd.img`, or overlay via unionfs in-guest, drop in `patched/*` libs / edited QML / `hmi-telecoding.ini` / `/home/root/cfg`, restart the HMI service, capture frames via the offscreen probe, and eyeball the PNGs.
3. The fullscreen candidate (`patched/`, hash-verified) + DHU profiles (`repos/peugeot-nac-android-auto-fullscreen/docs/validation/dhu/*.ini`) are ready for exactly this loop.

## Known limits
- No display/touch/CAN/audio hardware in emulation: HMI processes crash-loop via recovery services (see boot-full.log) unless run with the offscreen diagnostic initramfs. Vehicle functions (climate, camera, sensors) cannot be validated in QEMU — bench/car needed for those acceptance criteria (Steprant's checklist in their docs).
- TCG speed is not representative; measure performance on the car.
