# NAC Wave-4 hardware-boundary inventory (2026-12-12)

**Lane:** `zeron/dec12-w59-hw-bus-audit` (Wave 59, offline static audit — **no QEMU
was run in this lane**). Purpose: give Wave 60+ the exact hardware boundary of the
stock `/sbin/init` (systemd 204) OS so per-app userland shims can be replaced by
genuine QEMU device models / kernel-driver-level virtualization.

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Static analysis only; every claim below was read
from a repo file at the pinned SHA-256 (§0). Firmware bytes were never modified.

## 0. Verified artifacts (SHA-256, first 16 hex chars abbreviated in text)

| Path (relative to repo root) | SHA-256 |
|---|---|
| `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/boot/zImage-3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56` | `6b20aa706a3d155c…` |
| `firmware/w4-44.07.33.32/emulator/images/board-rt.dtb` | `805fa06aaa16293f…` |
| `firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img` | `6c83c8b1ca8dcdb9…` |
| `firmware/w4-44.07.33.32/emulator/images/kernel.config` | `095b8feeb7d84e8b…` |
| `…/rootfs-nand/ubifs-root/usr/bin/winston` (wayland-viv-compositor target) | `8aa49a085fd17a0d…` |
| `…/usr/bin/DispMgrDaemon` | `6862c0bd39761c2a…` |
| `…/usr/bin/DisplayConfigurationService` | `d1fdb8e9722177449…` |
| `…/usr/bin/CarInfo` | `62596a28d36f7cbc…` |
| `…/usr/bin/SensorFramework` | `52ff73ca71e27b9c…` |
| `…/usr/bin/sem_dm_server` | `c1a0bc50d330c515…` |
| `…/usr/bin/MotherboardLoader` | `ebfda27612a13a1b…` |
| `…/lib/modules/3.10.53…-rt56/kernel/drivers/mxc/gpu-viv/galcore.ko` | `f6dac46ba452b08f…` |
| `tools/native-lcdif.dtsi` | `6ad42b871a50d069…` |
| `tools/patches/qemu-11.1.4-lcdif.patch` | `4a143fa5fd1c91a9…` |
| `tools/patches/qemu-imx6-gpt-3mhz.patch` | `57c2cdcfbd17feaf…` |
| `emulator-rt/guest/stock-overlay/mask.list` | `efd11a81563e92f9…` |
| `evidence/carplay-s3-variants-2026-12-12-slot5/boot/units.tsv` | `cd4b28104b15b78a…` |
| `evidence/carplay-s3-variants-2026-12-12-slot5/boot/failed-units.txt` | `79cc8234ea0e77e7…` |
| `evidence/carplay-s3-variants-2026-12-12-slot5/boot/order.tsv` | `40100d35cdfe8263…` |
| `evidence/carplay-s3-variants-2026-12-12-slot5/boot/console.log` | `34398ac94a3bd030…` |

Other inspected trees (no per-file pins): `firmware/w4-44.07.33.32/unpacked/`
(rootfs-nand/ubifs-root, ui/media/datastore/ui, rwdata), `tools/stock_full_boot.py`,
`emulator-rt/guest/stock-overlay/` (README, mask.list, run/systemd/system/*),
`firmware/…/rootfs-nand/ubifs-root/lib/systemd/system/` (454 units) and
`etc/systemd/system/`. Board identity from the slot-5 boot console:
`Machine: Freescale i.MX6 Quad/DualLite (Device Tree), model: Continental Wave3
NAC Board`, kernel `3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56`
(SMP PREEMPT RT), CMA 192 MiB @ 0x44000000, `sched_clock: 32 bits at 3000kHz`.

## 1. Display / GPU / compositor

**Stock hardware path (static, from kernel.config + modules.builtin + units):**

| Layer | Stock component | Verified references |
|---|---|---|
| Scanout #1 (real HW) | IPUv3 + LDB → LVDS panel, `/dev/fb0` via `mxc_ipuv3_fb` | builtins `ldb.ko` (CONFIG_FB_MXC_LDB=y), `mxc_lcdif.ko`, `mxc_ipuv3_fb.ko`, `mxc_edid.ko`, `mxc_dispdrv.ko`, custom `CommunicateFB.ko`; console line `ccm: ldb_di_sel workaround only for top mux` |
| Scanout #2 (alt) | `mxsfb` LCDIF | builtin `mxsfb.ko` (CONFIG_FB_MXS=y); module `mxsfb_sii902x.ko` (HDMI bridge, CONFIG_FB_MXS_SII902X=m) |
| GPU | Vivante GC2000 via `/dev/galcore` | `galcore.ko` (drivers/mxc/gpu-viv) + `vivante.ko` DRM (CONFIG_DRM=m, CONFIG_DRM_VIVANTE=m) |
| Wayland compositor | **`winston`** — `/usr/bin/wayland-viv-compositor` is a symlink to `winston` (Vivante compositor, SyslogIdentifier=WESTON) | `lib/systemd/system/wayland.service`: Type=notify, WatchdogSec=10, WantedBy=oip-cpi-mandatory.target, EnvironmentFile=`/etc/default/wayland` |
| galcore gate | `wayland.service.d/wayland-patch.conf`: ExecStartPre polls `/dev/galcore` 50×, then `chown root:video /dev/galcore /dev/fb0; chmod g+r+w` | this poll is what kills stock `wayland.service` under QEMU (device absent) |
| Window manager | `ovip-core-ssw-window-manager.service` (masked in stock-overlay) | mask.list |
| Surface manager | `ovip-sys-hmi-uifwksurfacemanager.service` → `/usr/bin/ovip/UIFramework/ZoneManagement/SurfaceManager`, `Requires=wayland.service` | inactive/dead in slot-5 units.tsv (wayland masked) |
| HMI apps | `ovip-sys-hmi-uifwkmasterprocess.service` → `UIFwkMasterProcess -platform wayland`; `ovip-sys-hmi-systemapp.service` → `HMISystemApplication -platform wayland` (WatchdogSec=120) | active/running in slot-5 boot via overlay QPA overrides |
| Display services | `ovip-core-ssw-display-manager.service` → `/usr/bin/DispMgrDaemon` (WatchdogSec=9, unfocussed.target; strings: `/dev/lvds_ts`, `/dev/ttymxc4`, `/dev/vuc_pers`); `ovip-core-ssw-display-config.service` → `/usr/bin/DisplayConfigurationService` (opens `/dev/fb0`) | both `inactive dead` in slot-5 units.tsv |

**Emulator boundary (verified from patches/dtsi/native evidence):** QEMU upstream
`sabrelite` models neither IPUv3 nor galcore. `tools/patches/qemu-11.1.4-lcdif.patch`
instantiates QEMU's `imx6ul-lcdif` scanout **at the IPU1 address 0x02400000 with
GIC SPI IRQ 6 (IPU1 sync)**; `tools/native-lcdif.dtsi` adds the matching DT node
`fsl,imx28-lcdif@02400000`, fixed `panel_clk` 96 590 000 Hz (the exact round-trip
rate `mxsfb_enable_controller` demands — see the comment: a wrong rate makes
`clk_set_rate` fail −22 and LCDIF CTRL.RUN is never set → black 640×480), panel
1920×720 @ 96 583 680 Hz, hfp40/hbp88/hsw48, vfp13/vbp32/vsw3, 24-bit bus, 32 bpp.
Verified runtime shape on this lane's native Slot 2 evidence (STATUS-2026-12-12):
1920×720, 335 891 non-black px. Wave 60 note: this substitutes the *IPU* path only;
`DispMgrDaemon`/`DisplayConfigurationService`/`SurfaceManager` still need either
`wayland.service` (galcore) or the existing QPA substitutes.

## 2. Touch / input

| Boundary | Stock expectation | Verified reference |
|---|---|---|
| Touch panel (real HW) | eGalax I2C/USB touch → tslib | CONFIG_TOUCHSCREEN_EGALAX=m (`egalax_ts.ko`); `/etc/default/tslib-egalax`: `TSLIB_TSDEVICE=/dev/input/touchscreen0`, `TSLIB_CONFFILE=/usr/share/tslib/ts-egalax.conf`, `TSLIB_CALIBFILE=/etc/pointercal-egalax` (read by wayland.service) |
| LVDS touch | `/dev/lvds_ts` (DispMgrDaemon) | strings of DispMgrDaemon @ pin |
| CAN rotary / vehicle keys | stock vehicle input enters via VUC → CarInfo/SSW, not evdev; the *shipped* input ABI is command `0x20` (`ClientBroker::sltForceInputNotification` → CommandManager → `requestShow(HMI_2115)`) — used as the counted-HOME proof | STATUS-2026-12-12 G2 rows |
| uinput injection | kernel supports it | CONFIG_INPUT_UINPUT=m, CONFIG_INPUT_EVDEV=m, CONFIG_INPUT_EVBUG=m |
| Emulator today | QEMU `usb-tablet` on `usb-bus.3` (slot-5 `qemu-argv.txt`); native lane exposes it as `/dev/input/event0` (`NAC_NATIVE_TABLET=/dev/input/event0`, Slot-2 evidence) | qemu-argv.txt, STATUS board |

Wave 60: `usb-tablet`→evdev is a genuine kernel-stack path and should stay; the
rotary/pushbutton path should be virtualized at the VUC transport (§3), not by
per-app shims.

## 3. Vehicle bus / VUC / CAN / UARTs

**The decisive finding: the stock kernel has NO SocketCAN — `# CONFIG_CAN is
not set` (kernel.config).** All vehicle data reaches the i.MX6 through the VUC
co-processor behind custom char devices served by the in-tree `ntw` (RTP/RTPro
transport) driver. QEMU's `sabrelite` *does* model FlexCAN (`FlexcanState
flexcan[FSL_IMX6_NUM_CANS]`, `select CAN_FLEXCAN` — seen in the lcdif patch
context), but stock userland can never use it.

| Node / interface | Consumer (stock) | Verified reference |
|---|---|---|
| `/dev/vuc_canspy`, `/dev/vuc_tra` | `sem_dm_server` (Spy Engineering Mode daemon) | strings; `ovip-core-ssw-semdaemon.service` (WatchdogSec=45, unfocussed.target) |
| `/dev/vuc_swl` | `MotherboardLoader` (SWL hand-off to VUC) | strings |
| `/dev/vuc_aud`, `/dev/vuc_engsnd`, `/dev/vuc_key2` | `AudioSystemAdapter`, `SoundGenerator` | strings |
| `/dev/vuc_pers` | `DispMgrDaemon` | strings |
| `/dev/vuc_dab` | RTP router | `etc/rtprouter/rtprouter.cfg` (`deviceName=/dev/vuc_dab`) |
| SEM VUC messages | `etc/sem.conf` `[cc:VUC]`: SEM_VUC_TEMP_POWERAMP(0x1), TEMP_MOTHERBOARD(0x2), LC_STATE(0x3), SYSTEM_MANAGER_STATE(0x4), POWER_MANAGER_STATE(0x5), VLOW_STATE(0x6), CAN_LIFE_PHASE(0x7), CAN_CONTACT_STAT(0x8), ECO_MODE(0x9), … | sem.conf |
| `ntw` driver | console: `ntw: rtp version: 1.1.16` → `ntw: pers_vuc_init` → `ntw: amp_vuc_init` → `ntw: done init` (initializes under QEMU at ~28–29 s) | slot-5 console.log |
| `ttymxc0` | console + debug getty | `console=ttymxc0,115200` cmdline; `serial-getty@ttymxc0.service` (ovip-sys-debug.target) |
| `ttymxc3` | `ovip-sys-finish-swl.service` (`TTYPath=/dev/ttymxc3`) | unit file |
| `ttymxc4` | `DispMgrDaemon` | strings |
| `/dev/conti_usbdiag` | `CarInfo` (CAN lifephase to ATB diag) — builtin `usbdiag.ko`, CONFIG_USB_CONTIDIAG=y | strings of CarInfo; modules.builtin |
| Sensors | `ovip-core-ssw-sensorframework.service` → `/usr/bin/SensorFramework`, **ExecStartPre=`poll-for-path 50 /dev/gyro`** (GNSS_DIR=/etc/pos, WatchdogSec=15, Nice=-7, Before=oip-cpi-mandatory.target) | unit file |
| Outside temp (`exttemp`) | temperature reaches the status line through the SensorFramework/SEM sensor plane (signal 405 registration observed in earlier lanes); in the emulator the mock provider owns `com.contiautomotive.sensor`/`com.contiautomotive.sensorserver` on `/tmp/nac-sensor-bus` (`NAC_MOCK_VEHICLE_READY interfaces=ISensorServer,ISensorConnection …`) | slot-5 console.log; notes/ext-temperature-2026-12-06.md |
| D-Bus consumers | `ovip-core-ssw-carinfo.service` → `/usr/bin/CarInfo` (WatchdogSec=0) — active in slot-5 boot | units.tsv |

VUC baud/PHY details are **not statically verifiable from the rootfs** (the VUC
DT node lives in board DTBs; open question §8). The virtualization boundary for
Wave 60 is the `/dev/vuc_*` char layer: a QEMU `-device` or kernel-level fake
behind `ntw` would let `sem_dm_server`, `MotherboardLoader`, `CarInfo`,
audio/radio daemons run unmodified — instead of today's D-Bus-side mock vehicle
(`nac-mock-vehicle.service`) and per-app stubs.

## 4. Storage & partitions

**Stock (real HW):**
- eMMC `/dev/mmcblk1`: `p2` → `/mnt/mmc_ovip` ext4 ro; `p3` → `/mnt/mmc_ovip_rw`
  ext4 rw, after `fsck.ext4 -y` (rc 8 → retry, then `recovery emmc:7`);
  `usr/bin/early-init-storage.sh_NAND-eMMC` touches `/run/emmc_available`,
  `/run/emmc_mounted_ro`, `/run/emmc_mounted_rw` markers.
- Persistence: `/dev/persist` → `/Data/mnt-wt` (`etc/systemd/system/Data-mnt\x2dwt.mount`,
  `ConditionPathExists=/dev/persist`, OnFailure=phm-mpck.service).
  RCT/PCL persistent stores live under this write-through mount (see
  notes/re/rct-resource-install-schema.md for the store schema).
- Encrypted efs: `/Data/mnt-wt/public/.efs` → `/Data/mnt-wt/public/efs`,
  ecryptfs aes/32-byte key, sig `0b00000e00000000`, requires
  `keyprovider.service` + `rngd.service` (both masked in the overlay).
- Nav/speech data: `/mnt/oip_emmc_data` bind-mounted at `/opt/oip/speech`
  (`opt-oip-speech.mount`); `/media` = tmpfs 50000 (`media.mount`);
  NAND: `/dev/mtd0`, `/dev/mtd2`, UBI vols `/dev/ubi0_17`, `/dev/ubi0_60`
  (early-init scripts; `oip-ssw-nand-patrol.service` masked).
- Watchers: `early_init_partitions.service`, `emmc-mount(.service)`,
  `emmc-mount-rw.service`, `Data-mnt-wt.service` all `poll-for-path 50` on the
  markers/devices above — under QEMU these poll 50× then give up; all are
  masked in `mask.list` (21 lines, verified: storage set + sensorframework +
  lvds-tracer + iio-starter + nand-patrol + mdnsd/mms-device-monitor/rngd +
  wayland/window-manager + recovery@ + restore-system-time +
  unique-machine-id).

**Emulator (verified):** `-drive file=rootfs-sd.img,format=raw,snapshot=on
-device sd-card,bus=sd-bus` → kernel `mmc0: new high speed SD card … QEMU!
1.00 GiB` → `/dev/mmcblk3`, whole-device ext4, **no partition table**, booted
with `root=/dev/mmcblk3 rootwait` and `NAC_FULLOS_INITRD_ROOT root=mmcblk3
init=/sbin/init` (slot-5 console/argv). `snapshot=on` compatibility is good:
every mount target that would need eMMC/NAND/persist is masked, and the stock
ext4 root on mmcblk3 is never written. A Wave-60 partitioned image (GPT with
p2/p3 + a `/dev/persist`-equivalent) is the genuine path to unmask
`emmc-mount*`, `Data-mnt-wt` (RCT/PCL) and `media-datastore` without shims.

## 5. Audio & USB UDC

- **USB controller:** ChipIdea builtin — `ci_hdrc.ko`, `ci_hdrc_imx.ko`,
  `usbmisc_imx.ko`, `ehci-hcd.ko`, `phy-mxs-usb.ko` (modules.builtin). QEMU
  models this on sabrelite (`select USB_CHIPIDEA`); the stock lane's
  `usb-tablet` attaches on `usb-bus.3` — verified working.
- **Custom hub/diag:** builtin `ovipusbhub.ko` + `ovipusbhubgpio.ko`
  (CONFIG_USB_OVIPUSBHUB=y) and `usbdiag.ko` (CONFIG_USB_CONTIDIAG=y →
  `/dev/conti_usbdiag`, used by CarInfo).
- **UDC/gadget:** `udc-core` builtin; modules `g_ffs.ko` + `gadgetfs.ko`
  (CarPlay NCM/FFS path), `libcomposite`, `g_ether`, `g_ncm`, `g_serial`,
  `g_mass_storage`, `g_zero`, `g_cdc`. The CarPlay feasibility verdict
  (notes/CARPLAY-FEASIBILITY-2026-11-27.md) stands: wired NCM `g_ffs` gadget +
  MFi coprocessor + fixed 7SD/7HD screen types are the shipped expectations.
- **Audio:** SoC sound as modules — `snd-soc-fsl-ssi/esai/spdif/hdmi/asrc`,
  `snd-imxesai(.sdmamux)`, `snd-soc-imx-audmux`, generic codec/SSI, and the
  Continental `snd-soc-imx-ovipbt.ko` (CONFIG_SND_SOC_IMX_OVIPBT=m,
  CONFIG_SND_SOC_OVIPBT=m); PCM DMA config y. Userspace: `/etc/asound.conf`
  defaults to the **PulseAudio** plugin; services `ovip-core-audio-*`
  (system-adapter, sound-generator + soundgen-beep/ringtone/waitmsg variants,
  shm-updater, pulse-monitor) and `media-audiomanager.service`.
  VUC-side audio keys/streams: `/dev/vuc_aud`, `/dev/vuc_engsnd`, `/dev/vuc_key2`.
- **Phone/USB HID:** `etc/udev/rules.d/10-ipod-usbhid.rules` unbinds Apple
  iPod devices (`ENV{PRODUCT}=="5ac/12*/*"`) from `usbhid` so the shipped stack
  can claim the HID interface — relevant to CarPlay/MFi USB provisioning.
- Emulator gap: no ALSA device exists in the guest (null sink by design, D5);
  a Wave-60 genuine path is QEMU's i.MX6 audio (e.g. an esai/ssi model or
  simply a dummy sound card so `snd-soc-imx-*` probes cleanly).

## 6. Stock systemd unit → QEMU / kernel gap map

Live-state column from `evidence/carplay-s3-variants-2026-12-12-slot5/boot/`
(slot-5 counted PASS boot, `boot_rc=0`, `rootfs_sha_match=true`): `failed` =
bluetooth.service only (failed-units.txt, 1 line); `inactive dead` = the three
wayland-dependent units; all other listed units active. Static-only rows come
from unit files + mask.list.

| Stock unit | Slot-5 state | Root hardware gap | Genuine Wave-60 replacement |
|---|---|---|---|
| `wayland.service` | masked (would poll `/dev/galcore` 50×) | Vivante GPU MMIO unmodelled | keep LCDIF scanout + Qt offscreen/Xvfb QPA, or model galcore (large); genuine priority: low |
| `ovip-core-ssw-window-manager.service` | masked | same as wayland | same |
| `ovip-core-ssw-display-manager.service` (`DispMgrDaemon`) | inactive dead | needs wayland.target + `/dev/lvds_ts`, `/dev/ttymxc4`, `/dev/vuc_pers` | vuc device model (§3) + LVDS ts model; untested |
| `ovip-core-ssw-display-config.service` (`DisplayConfigurationService`) | inactive dead | starts in unfocussed.target; opens `/dev/fb0` | unmask once fb0/LCDIF path is default; untested |
| `ovip-sys-hmi-uifwksurfacemanager.service` (`SurfaceManager`) | inactive dead | `Requires=wayland.service` (masked) | same as wayland |
| `bluetooth.service` | **failed** | CSR/Hydra BT: `unifi_sdio.ko`, `hydra_*.ko`, `sdio_uif_csr.ko`, `csr_sdio_mmc.ko`, `uart.ko` ("Bluetooth HYDRA UART driver"), `oska.ko`; udev `40-hydra.rules` (`ptap` 0666); BT over UART/SPI co-processor | virtual SDIO/BT co-processor or keep masked; hciattach absent |
| `ovip-core-ssw-sensorframework.service` | masked | `poll-for-path 50 /dev/gyro` never satisfied | IMU/gyro device model or kernel-level `iio`/gyro stub |
| `iio-starter.service` | masked | iio hw absent | same as gyro |
| `ovip-core-ssw-lvds-tracer.service` | masked | `/dev/lvds_ts` absent | LVDS touch model |
| `oip-ssw-nand-patrol.service` | masked | `/dev/mtd0`, `/dev/ubi0_*` absent | optional mtd/ubi emulation |
| `Data-mnt\x2dwt.mount` (+`.service`) | masked | `/dev/persist` absent | partitioned SD/eMMC image with a persist partition |
| `Data-mnt\x2dwt-public-efs.mount` (+`.service`) | masked | ecryptfs + `keyprovider.service` + `rngd` | provide keyprovider mock + unmask; ecryptfs is kernel-supported (kernel.config has ecryptfs in fs/) |
| `media-datastore.service` / `-rw.service` | masked | eMMC mounts (`/run/emmc_mounted_*`) absent | partitioned image (§4) |
| `emmc-mount.service`, `emmc-mount-rw.service`, `early_init_partitions.service` | masked | mmcblk1 p2/p3 absent | same |
| `restore-system-time.service`, `oip-ssw-unique-machine-id.service` | masked | RTC/persist identity stores | RTC device + persist store |
| `mdnsd.service`, `mms-device-monitor.service`, `rngd.service` | masked | network/hardware-adjacent; rngd needs HW RNG entropy | unmask rngd with virtio-rng-like source if feasible; others network mocks |
| `recovery@.service` | masked by design | OnFailure escalation would restart the node | keep masked (diagnostic lane) |
| `ovip-core-ssw-semdaemon.service` (`sem_dm_server`) | not in slot-5 set (unfocussed.target not reached) | `/dev/vuc_canspy`, `/dev/vuc_tra` | vuc device model — highest-leverage (§3) |
| `ovip-sys-finish-swl.service` | not reached | `/dev/ttymxc3` + SWL transport (second sd-card noted in STATUS) | ttymxc3 model / SWL drive lane |
| `wifi.service`, `connman.service`, `wpa_supplicant*` | connman active in slot-5 boot | CSR SDIO Wi-Fi (`unifi_sdio.ko` 6.9 MB) absent | Ethernet NIC (`imx.enet`) already genuine; Wi-Fi stays mocked |
| Kernel-level (no unit) | — | `imx_thermal tempmon.11: invalid sensor calibration data / failed to get sensor data` (slot-5 console); `GIC CPU mask not found` ×2; GPT boot-timestamp adjust fails (`unsupported boot GPT-freq`, div-by-zero recovered; mitigated by `qemu-imx6-gpt-3mhz.patch` CLK_HIGH_DIV=3 MHz + `-device loader,addr=0x02098000,data=0x349`) | supply calibration data via DTB or accept thermal probe failure; GPT fix already merged in the native build |

**Boot health context:** slot-5 was a counted PASS — 21 units in units.tsv, 1
failed, 3 inactive-dead, 36 ordering edges all present (`present=1`,
`order.tsv`). The map above is the boundary that has to move, not a boot bug.

## 7. Wave-60 priorities derived from this map

1. **VUC device model** (`/dev/vuc_*` + SEM): unblocks sem_daemon, CarInfo,
   DispMgrDaemon, audio/radio daemons unmodified; retires the biggest shim set.
2. **Partitioned storage image** (persist + mmcblk1-style p2/p3 on SD):
   unblocks RCT/PCL (`/Data/mnt-wt`), media-datastore, machine-id.
3. **Sensor/gyro node** (`/dev/gyro`): unblocks SensorFramework with a real
   ExecStartPre pass instead of masking.
4. Keep `usb-tablet`→evdev; keep LCDIF+GPT patches; leave galcore/CSR-BT/Wi-Fi
   modeled-last (cost >> value vs their shims).

## 8. Open questions / unknowns

- VUC baud rate, protocol framing and DT node contents (board DTBs not
  decompiled in this lane; `tools/native-lcdif.dtsi` header says board-rt.dtb
  decompilation exists but the full DTS is not committed here).
- Whether `/dev/vuc_*` nodes are created by the `ntw` driver on QEMU (console
  shows `ntw: done init`; node presence not observed in this audit).
- `exttemp`: no standalone stock binary/unit found in the audited scope; the
  temperature path verified here is SEM `SEM_VUC_TEMP_*` → sensor plane →
  status line (mock: signal 405 registration, earlier lanes).
- ecryptfs mount viability under the emulator kernel (config present, untested
  in this lane).

---
`vehicle_tested=false` · `installable=false` · `installability_verified=false` ·
offline static audit, 0 QEMU runs in this lane.
