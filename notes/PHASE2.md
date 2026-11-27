# Phase 2 — safety-first plan (no bench hardware) + wishlist answers

> Historical on-car safety plan. Still the reference for the on-car procedure;
> for current project state read `HANDOFF.md` first.

Date: 2026-11-22. Constraint: no NAND flashing (no bench, no backup/restore); only reversible runtime mods via the verified USB-serial device model root, plus OBD telecoding / browser channel.

## 1. USB ports on the 208 (Wave 3)
- Wave 3 hardware has **2 USB ports** (forum-peugeot 140505 table: D2–D5 = USB x2; only HW21 has x1). Both are i.MX6 USBOH3 host ports; the kernel probes anything that enumerates on either.
- **Firmware updates only work from the FIRST USB port** (mittns.de FAQ) — but the device model does not care: plug the Pi into whichever port currently does wired CarPlay (a known-good data port). If a port is charge-only in your trim, no data enumerates there — use the CarPlay port.

## 2. Apple CarPlay over Bluetooth/wireless — firmware evidence (44.07.33.32)
- The wireless CarPlay stack **is compiled in**: `usr/lib/ovip/Conn/libCarPlayAL.so` contains `CCarPlayBluetoothManager.cpp`, `BluetoothFrameworkService`, `BLUETOOTH_FEATURE_PRESENT`, `conn_USB` vs `conn_WLAN` connection types, `CCarPlayConnectionManager`; `usr/lib/cinemo/libNmeCarPlay.so` has HomeKit pair-setup/pair-verify (the wireless pairing crypto); WiFi AP config exists (`ERG_OVIP_WIFI_AP_NAME` in the EmbRegistryIDs CSV; the NAC runs a WiFi hotspot).
- Feature flag: telecoding zone **2108 / `DZR` = `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`** ("CarPlay feature activation"), zone 2133 = CarPlay private mode. Wired CarPlay uses the USB NCM gadget (`carplay_ncm.sh`, g_ffs MAC 22:22:22:33:d1:70, `ERG_OIP_MMS_IPOD_DIPO_NCM_IP` 192.168.10.10).
- Conclusion: wireless CarPlay (BT pairing + WiFi) is implemented in your firmware; whether a given phone/session uses WLAN depends on the connection type the phone negotiates. Practical test: pair the iPhone over BT and see if the NAC offers WLAN — or inspect at runtime via the browser channel / SEM (`sem_*` D-Bus) once rooted. There is **no separate "wireless CarPlay" telecoding zone** in the public nac.json — if it's locked, it's likely a license/registry gate; check `hmi-telecoding.ini` / EmbRegistry at runtime. Worst case: the DIPO service can be fed a WLAN connection type via its D-Bus config (`CCarPlayServiceConfiguration` / CE_CONF_Properties) — auditable in `decomp/` if we decompile libCarPlayAL/libCarPlayAppFwkService.
- **Decompile confirmation (Ghidra, `decomp/libCarPlayAL.c`, 1480 fns):** `CCarPlayConnectionManager` handles `CE_DEV_ConnectionType` (USB vs WLAN) via `sltIntNewConnectionState`; `CCarPlayBluetoothManager` (`CCarPlayBluetoothManager.cpp`, `sltBTServiceStarted/Stopped`, `sltNewBTPermissionState`) manages BT; `isSamePhoneConnectedOverBT` / `getLastDeviceBTAddress` track the BT-paired phone; the wireless trust store is the PCL key **`ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST`** (written by `CCarPlayDiagnosis::writeDeviceIDCacheToPersistency`) with BT MAC from `ERG_OIP_HWI_BT_MACADDR`; feature gate read from **`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`** (telecoding zone 2108). WiFi side: `Telecoding_Fct_WIFI` / `Calibration_Fct_WIFI` zones + `ERG_OVIP_WIFI_AP_NAME` (the NAC's own hotspot SSID) — i.e. the NAC runs its own WiFi AP, which is exactly what wireless CarPlay uses. So: CarPlay-over-BT/WiFi = feature flag 2108 ON + iPhone BT-paired (lands in TRUSTED_DEVICE_LIST) + WiFi AP up + phone negotiating WLAN transport. No separate wireless license flag found in the public registry CSV.

## 3. Light, reversible mods (no NAND writes) — the safe set
All of these happen in RAM/overlay and revert on reboot or via disable_unionfs.sh:
1. **Root via device-model milestone** (verified): Pi gadget, guest script `reboot` (test) → `telnet`/`sed`. Nothing is written to NAND by the guest script itself except the passwd sed (also reversible by restoring the line).
2. **Vendor unionfs overlay** (`/etc/enable_unionfs.sh` → reboot): patched files live in a tmpfs layer; `disable_unionfs.sh` + reboot = stock. Use for: fullscreen CarPlay/AA patched libs (`patched/`, hash-verified), custom QML themes, service masks for performance (disable connman/mqtt/DLT online logging: `ovip-sys-conn-*`, `conn-mqtt-*`, `ltdlt*`).
3. **`/home/root/cfg`** (AA video config read by `libAndroidAutoAppLogic.so`): screenWidth/Height, margins, videoDPI, videoResolution — set via the device model's `cfg` guest script or directly with root; takes effect on next phone plug-in, no reboot.
4. **OBD telecoding** (arduino-psa-diag/PyPSADiag, NAC key `D91C`): zone 2108 CarPlay on/off, 2133 private mode, display zones 0124–012B, `URL_PSA` browser channel (zone 0110). Backup before change, restore after.
5. **Fullscreen CarPlay/AA**: apply `patched/` libs + AA QML via overlay; bench acceptance in QEMU first (we have full-rootfs emulation working: `tools/qemu_drive.py`, live boot demoed — kernel 3.10.53 → root shell on real rootfs → insmod usbserial/pl2303 OK).

## 4. Performance / custom UI
- Performance: mask online/telemetry services in the overlay (connman, mqtt health monitor, DLT daemons), disable DLT logging to storage, raise swappiness? (no swap on NAND — skip), limit wayland compositor effects if any. Measure in QEMU first (TCG is not representative for speed — measure on the car via `top` over the telnet guest script).
- Custom UI: QML themes live in `media/datastore/ui/HMIResources/Universes/Pixel_*` (Peugeot = Pixel universe; brands: hypnose=DS, essentiel, fiat, gm, toyota). Replace/patch QML in the overlay (QML is interpreted at runtime — safe), plus `ScreenAreas.ini` if geometry changes. Test in QEMU (HMI offscreen probe per psa_NAC-emulator).

## 5. What NOT to do
- Never flash a modified SWL (signature enforced; leaked key can't sign) — brick risk with no backup path.
- Never write the SPI-NOR bootloader or OCOTP fuses.
- Don't run the device model while driving; the head unit reboots for some guest scripts (use `cfg`/`telnet` which don't reboot).
