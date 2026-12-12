# Native Stock-OS Virtualization Gaps (2026-12-12)

**Safety:** `vehicle_tested=false`, `installable=false`, `installability_verified=false`.
All QEMU runs use `snapshot=on` through `tools/qemu_gate.sh` (Slot 2 pinned). No
shipped firmware/QML/binary bytes were edited.

## 1. Slot 2 Baseline Boot Summary

Command:
```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 NAC_RT_STREAM_PARK=0 \
NAC_ASSETS=/tmp/nac-w59/native-stock-os \
sh tools/qemu_gate.sh python3 tools/native_qemu_smoke.py \
  --stock-os --out evidence/native-stock-os-2026-12-12-slot2 --deadline 180
```

Evidence: [`evidence/native-stock-os-2026-12-12-slot2/`](../../evidence/native-stock-os-2026-12-12-slot2/result.json)
(`result.json`, `console.log`, `units.tsv`, `failed-units.txt`, `screendump.png`).

- **Kernel & LCDIF `/dev/fb0`:** `mxsfb 2400000.lcdif: initialized` at `3.5 s`; QMP screendump is `1920x720`.
- **USB Tablet (`udevd`):** `systemd-udevd` (v204) probed `usbhid` + `hid-generic` and bound `QEMU QEMU USB Tablet` (`0627:0001`) on `ci_hdrc.2` (`input0`) at `20.5 s` without manual `mknod`.
- **Systemd & D-Bus:** `switch_root` to `/sbin/init` at `7.7 s`; `NAC_FULLOS_BUS_READY` + `NAC_FULLOS_PREPARE_DONE` at `17.6 s`; `multi-user.target` `active`.
- **Watched units (`units.tsv`):** 20 watched units (`17` `active`, `3` `inactive/dead`: `ovip-core-ssw-display-config.service`, `ovip-core-ssw-display-manager.service`, `ovip-sys-hmi-uifwksurfacemanager.service`).
- **Failed units (`failed-units.txt`):** 2 failed units (`bluetooth.service`, `conn_recovery@bluetooth.service`), plus `[FAILED] Failed to set up automount Data-mnt\x2dwt.automount` in `console.log`.
- **Framebuffer scanout:** `nonblack_pixels: 0` (`1920x720` black). At `180.3 s` wall time (`report.sh` was mid-output, before `NAC_FULLOS_REPORT_DONE`).

---

## 2. Ranked Hardware / Kernel / Compositor Gaps

### P0 — Vivante `/dev/galcore` & `wayland-viv-compositor` -> `/dev/fb0`
- **Observed:**
  - `mxsfb 2400000.lcdif: initialized` creates `/dev/fb0` (`1920x720`), but `wayland.service` (`/usr/bin/wayland-viv-compositor`) is masked by `stock-overlay/mask.list`, and `ovip-core-ssw-display-config.service`, `ovip-core-ssw-display-manager.service`, and `ovip-sys-hmi-uifwksurfacemanager.service` are skipped when `/run/nac-software-compose` exists (`inactive/dead`).
  - `rt-stock-full.cpio.gz` runs `libNacStreamBridge.so` targeting `10.0.2.2:5955` (`NAC_RT_GLDIAG ... renderer=Gallium 0.4 on softpipe`), not `/dev/fb0`.
  - Inspecting the unmodified stock rootfs shows `/etc/wayland/compositor.conf` sets `fb = /dev/fb0` and `plugin = ivi, viv-output, xkb, screenshooter, notify`. Only `/usr/lib/libwlxs-viv-output.so` is shipped (no `fbdev` or `drm` output plugin); it calls Vivante `libGAL` (`gcoOS_InitLocalDisplayInfo`, `gco2D_Blit`, `gcoSURF_Construct`) and `wayland.service` polls `/dev/galcore` for 50 s.
  - Stock Qt5 ships `libqwayland-egl.so`, `libqwayland-generic.so`, `libqeglfs.so`, `libqminimalegl.so`, `libqminimal.so`, and `libqoffscreen.so` (no `libqlinuxfb.so`).
- **Next work package:** Either (a) implement a QEMU/kernel `/dev/galcore` + Vivante 2D scanout bridge to `/dev/fb0`, or (b) add a compositor-level `libwlxs-fbdev-output.so` plugin + software-GL `libEGL`/`libGLESv2` so unmodified `wayland-viv-compositor`, `DispMgrDaemon`, `SurfaceManager`, and `WindowManagerService` render directly onto `/dev/fb0`.

### P1 — I2C Bus 1 (`21a4000.i2c` / `i2c-1`) Timeouts
- **Observed:** `console.log` logs `i2c i2c-1: i2c_imx_check_bus i2c_imx_xfer end FFFFFFFB SCL:0 & SDA:0` and `i2c i2c-1: Timeout!` every ~7 s (e.g. `addr:21`), burning kernel time and slowing boot (~80 s guest time vs ~180 s wall time).
- **Next work package:** Fix `hw/i2c/imx_i2c.c` in QEMU (clean NACK / idle SCL+SDA state when no slave is present) or attach dummy I2C-1 slaves so transfers complete immediately instead of timing out.

### P2 — NAND (`ubi0_17`) / eMMC (`mmcblk1p2/p3`) Storage & `Data-mnt\x2dwt.automount`
- **Observed:** `[FAILED] Failed to set up automount Data-mnt\x2dwt.automount` in `console.log`. `stock-overlay/mask.list` masks 14 NAND/eMMC mount/storage units while `prepare.sh` mounts tmpfs on `/var`, `/Data`, `/media`, and `/dev/shm`.
- **Next work package:** Either mask `Data-mnt\x2dwt.automount` alongside `Data-mnt\x2dwt.mount` or back `/Data` with a virtual snapshot block/MTD device at the QEMU/DTB boundary.

### P3 — USB OTG / UDC Gadget (`ci_hdrc.0/1/2`)
- **Observed:** `ci_hdrc ci_hdrc.0: doesn't support gadget` (same for `ci_hdrc.1`, `ci_hdrc.2`). USB host works (`usb-tablet` on `ci_hdrc.2`), but device-role / gadget mode (needed for native CarPlay/ADB USB role switching) is unavailable.
- **Next work package:** Enable ChipIdea UDC gadget support in QEMU/DTB for OTG role-switch testing.

### P4 — Bluetooth (`bluetooth.service`, `conn_recovery@bluetooth.service`)
- **Observed:** Both units failed (`active=failed sub=failed`, `btsvc_main` exit 1). Stock unit expects CSR8811/CSR SDIO (`csr_sdio_mmc.ko`, `uart.ko`, `csr_powerup.service`).
- **Next work package:** Emulate a minimal virtual HCI UART/SDIO device in QEMU or isolate BT hardware probing cleanly.

### P5 — SPI (`2018000.ecspi`), Audio DSP (`Dirana3`), and VUC/CAN
- **Observed:** `spi_imx 2018000.ecspi: cannot get the TX DMA channel!`; `imx-generic-ssi sound_bluetooth.21` and `imx-spdif sound-spdif.26` probe, while Dirana3 DSP (`/dev/dirana_boot.pipe`) is absent; `ntw: pers_vuc_init` and `ntw: amp_vuc_init` load, while vehicle CAN/VUC buses need QEMU SocketCAN/serial peers.
- **Next work package:** Wire SDMA/SPI DMA channels in QEMU if needed for VUC/DSP, and attach SocketCAN (`flexcan`) + virtual VUC UART peer on `ttymxc*`.
