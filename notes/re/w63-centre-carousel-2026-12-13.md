# W63 — Centre stock carousel (`HMI_2115`) and statusline widgets on native `--stock-os` Wayland

**Safety:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Offline root-cause audit + virtualization-boundary
fix only; no QEMU run, no shipped firmware/QML/binary bytes modified, no host-drawn UI.

## 1. Audited Live Evidence (Read-Only)

- `/tmp/w62-p0-mesa-slot3/console.log` + `result.json` (`verdict="p0-genuine-compositing"`, `1920x720`, `nonblack=335891`, `0` failed units)
- `/tmp/w62-p0-mesa-diag-slot4/console.log` + `result.json` (`NAC_STOCK_GAL_DIAG=1`, same `335891` bare sidebar pixels)

## 2. Proven Root Cause (Why Only Bare Blue Sidebars Rendered)

In both live Mesa Wayland runs, `HMIInternalApplication` rendered its left and right
sidebar background panels (`335,891` px), while the centre carousel (`HMI_2115` /
`MenuPopup_GeneralMenuLogic.qml`) and statusline clock/temperature/icons stayed blank.
Four concrete virtualization-boundary gaps caused this:

1. **`stage.sh` `NAC_FULLOS_STAGE_GAL_SKIP` stripped non-display ordering, bus, QML, and watchdog drop-in settings.**
   - When `NAC_STOCK_GAL_SHIM=1` (`with-gal-shim` present), `emulator-rt/guest/stock-overlay/stage.sh`
     skipped all 6 W5 `zz-nac-qemu.conf` drop-ins (`ovip-core-ssw-display-*`,
     `ovip-sys-hmi-uifwk*`, `ovip-sys-hmi-systemapp`) to avoid `-platform offscreen` and
     `ConditionPathExists=/tmp/.X11-unix/X0`.
   - Side effect proven in `/tmp/w62-p0-mesa-slot3/console.log`:
     - `NAC_FULLOS_ORDER earlier=ovip-sys-hmi-uifwkmasterprocess.service later=ovip-sys-hmi-uifwkappprocess.service present=0`
       (plus 5 missing `After=` edges on `ovip-sys-hmi-uifwkmasterprocess.service`).
     - **`HMIInternalApplication` (`pid=2205` slot 3, `pid=2209` slot 4) started BEFORE `UIFwkMasterProcess` (`pid=2206` slot 3, `pid=2210` slot 4)!**
       This broke `HMIInternalApplication`'s initial `ClientBroker` registration against `org.ovip.uifwk`,
       leaving `ClientId=""` on `sgnShowStatusLineGroup` and `NAC_FULLOS_HMIAFKW_STATE internal=0 settings=0 com=0`.
     - `NAC_FULLOS_HMI_UNIT prop=Environment` lacked `QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1`,
       `DBUS_SYSTEM_BUS_ADDRESS`, `DBUS_SESSION_BUS_ADDRESS`, and TCG-safe `WatchdogSec`/`Timeout*Sec`.
2. **`SettingsSharedMemory::getDateTimeDisp()` was `FALSE` (clock/temp intentionally hidden by stock `TimeGroup`).**
   - DLT in `/tmp/w62-p0-mesa-slot3/console.log` lines 12649–13197 proves `TimeGroup` is
     alive and receiving `CarInfo` `DisplayTypeUpdated`, but repeatedly queries
     `uifwk::InternalAppImpl::isDateTimeDisp()` → `SettingsSharedMemory::getDateTimeDisp : FALSE`.
   - `nac-datetimedisp.service` (which seeds `ERG_DSN_BTEL_DATE_TIME_DISP_000=1` and
     `CExtTemperature` via real `pclKeyWriteData` before `UIFwkMasterProcess` starts) was
     skipped because `/run/nac-full/with-datetimedisp` was not created in `stock_gal=1` mode.
3. **No stock LUC enable or vehicle HOME (`0x20`) input command was issued on boot.**
   - On an empty `/Data` tmpfs (no saved LUC app) and with no physical `/dev/vuc_key`
     HOME press, neither `org.ovip.uifwk.clientbroker.sltLUCEnable` nor
     `sltForceInputNotification(V:s:HMIInternalApplication, i:32)` (`0x20` →
     `CommandManager` → `CCarouselHandler::sltInputCommandReceived` →
     `ScreenManager::requestShow(HMI_2115)`) was ever called.

## 3. Virtualization-Boundary Fix Implemented

All changes live in `emulator-rt/guest/stock-overlay/stage.sh` (which is **already
refreshed into `gal.cpio.gz` by `tools/build_gal_shim_overlay.py`**, so no packing-hook
change is needed):

- **Restore non-display stock-Wayland drop-ins (`zz-nac-stock-wayland.conf`)** for
  `ovip-sys-hmi-uifwkmasterprocess.service`, `ovip-sys-hmi-uifwkappprocess.service`,
  `ovip-sys-hmi-systemapp.service`, and `ovip-sys-hmi-uifwksurfacemanager.service`:
  - Restores `After=` ordering (`nac-datetimedisp.service` → `uifwkmasterprocess` → `uifwkappprocess` / `systemapp` / `uifwksurfacemanager`, plus `wayland.service` and `carinfo`).
  - Restores `QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1`, `DBUS_SYSTEM_BUS_ADDRESS`,
    `DBUS_SESSION_BUS_ADDRESS`, and TCG-safe `WatchdogSec`/`Timeout*Sec`.
  - **Never overrides `ExecStart` or `-platform`** (shipped units stay on stock `-platform wayland`).
- **Enable `nac-datetimedisp.service` in `stock_gal=1` mode** by touching
  `/run/nac-full/with-datetimedisp` in `stage.sh`, seeding `ERG_DSN_BTEL_DATE_TIME_DISP_000`
  and `CExtTemperature` via real PCL before `UIFwkMasterProcess` starts.
- **Stage `nac-broker.service.d/zz-nac-stock-carousel.conf` (`ExecStartPost=`)** to
  invoke stock `org.ovip.uifwk.clientbroker.sltLUCEnable` and stock vehicle HOME input
  `sltForceInputNotification(V:s:HMIInternalApplication, i:32)` (`0x20`) via
  `/tmp/nac/libNacDbusCall.so`.

## 4. Offline Verification

- `python3 -m unittest discover -s tests -p "test_stock_wayland_carousel.py" -v`
- `python3 -m unittest discover -s tests -p "test_native_gal_shim.py" -v`
