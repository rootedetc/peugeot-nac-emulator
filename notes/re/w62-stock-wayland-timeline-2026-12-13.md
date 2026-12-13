# W62 — Stock `--stock-os` Wayland / SurfaceManager / broker timeline (sanitized)

**Safety:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Both audited runs are read-only `--stock-os`
lanes through `tools/qemu_gate.sh` with `snapshot=on`; the read-only rootfs
SHA-256 is identical before/after in both (`6c83c8b1…` `sha_match=true`).
No QEMU was started for this audit, no code or shipped bytes were changed.
Raw serial/DLT dumps stay in `/tmp`; this note keeps counts, markers and the
exact state transitions only.

## 1. Sources

| Run | Gate slot | PIDs (HMI / sysApp / master / SurfaceManager / winston / DispMgrDaemon) | Session facts |
|---|---|---:|---|
| `/tmp/w61-p0-verify-slot3/console.log` (+ `result.json`) | 3 | `2111` HMIInternalApplication, `2141` HMISystemApplication, `1816` UIFwkMasterProcess, `1815` SurfaceManager, `1723` winston, `1324` DispMgrDaemon | `display=none` + QMP screendumps, wall 354.5 s, 21 frames, `pass=false` |
| `/tmp/w61-p0-diag-slot4/console.log` (+ `result.json`) | 4 | `2129` HMIInternalApplication, `2166` HMISystemApplication, `1914` UIFwkMasterProcess, `1912` SurfaceManager, `1838` winston, `1351` DispMgrDaemon | same lane plus `NAC_STOCK_GAL_SHIM diag=1` (loader `LD_DEBUG` on the HMI/compositor), wall 370.4 s, 21 frames, `pass=false` |

Both runs: `NAC_FULLOS_DISPLAY_MODE mode=stock-wayland`,
`NAC_FULLOS_SOFTWARE_COMPOSITOR=0 gal=1`,
`NAC_FULLOS_FB_BRIDGE mode=stock-wayland bridge_pids=none native_fb_journal=0`,
`NAC_FULLOS_HMI_STREAM connected=0`, `NAC_FULLOS_FAILED_COUNT n=0`,
`NAC_FULLOS_ORDER_COUNT edges=32 missing=7 lane=offscreen`,
`NAC_FULLOS_CRASH_REPORT state=absent`, `NAC_FULLOS_READY verdict=no-systemd failed_units=0`.
Only display-shaped DLT records reach the console: `report.sh` dumps each 5 MB
`/tmp/dltoffline/*.dlt` through `dlt-convert -a | grep -aiE
'DispMgr|DisplayConfig|DisplayManager|SurfaceManager|wayland|display|…' | tail -n 120`,
so the trace below is the **`UISM Surf`** context only (360 records slot 4,
240 slot 3). HMI/Afwk/broker contexts are *not* in these dumps.

## 2. Boot / service timeline (wall seconds, slot 4; slot 3 in brackets)

`mxsfb 2400000.lcdif: initialized` 4.1 s → `INITRD_ROOTFS mounted=1` 6.1 s →
`STAGE_DONE` 10.1 s [12.1] → `PREPARE_DONE` 24.3 s → `NET_READY` 26.3 s →
`HMI_ASSETS_DONE` 36.4 s [38.4] → `MULTIUSER active=active` 66.7 s →
`REPORT_DONE` 319.6 s [303.7].

All display/HMI units **active**: `wayland.service` (stock
`wayland-viv-compositor`, *not* masked — the GAL-shim cpio reports
`mask_removed=wayland.service`), `ovip-sys-hmi-uifwksurfacemanager.service`,
`ovip-sys-hmi-uifwkmasterprocess.service`, `ovip-sys-hmi-uifwkappprocess.service`,
`ovip-sys-hmi-systemapp.service`, `ovip-sys-hmi-start-luc.service`,
`ovip-core-ssw-application-framework.service`,
`ovip-core-ssw-display-config.service`, `ovip-core-ssw-display-manager.service`,
`ovip-core-ssw-carinfo.service`, `date-and-time.service`, `dlt.service`.
Only `ovip-sys-conn-carplayapplication.service` is inactive/dead.

Live processes (identical in both runs): HMIInternalApplication,
HMISystemApplication, UIFwkMasterProcess, SurfaceManager (`R running`),
wayland-viv-compositor, DispMgrDaemon, DisplayConfigurationService,
ApplicationFwkCore, NodeStateManager, node-startup-controller, CarInfo,
date-and-time, dbus-daemon. **No process died and no crashDump tarball was
produced** — the W5-era `SurfaceManager` SIGSEGV does not occur on this lane.

Bus ownership: owned = `org.ovip.uifwk`, `org.ovip.uifwk.hmilc`,
`com.ovip.uifwk.internalApplicationService`,
`com.contiautomotive.DisplayManager`, `com.ovip.afw.ApplicationExecutionControl`,
`sensor`, `sensorserver`, `carinfo`, `…DateAndTime`, `org.genivi.NodeStateManager`.
**Not owned:** `com.ovip.carplay.CarPlayQtService`,
`com.contiautomotive.DisplayConfigurationService`.

## 3. Surface lifecycle — the only surface in the whole session

Only one client surface ever registers, in both runs:
`1.<HMI-pid>.surfaces.zones.uifwk.ovip` (slot 4: `1.2129…`, 97 mentions in
the log; slot 3: `1.2111…`, 62 mentions). Per cycle the `UISM Surf` state transitions are,
in order:

```
WaylandIviShell::flush
WaylandIviShell::sltSocketNotification(6)      (wl_display_get_fd)
WaylandIviShell::dispatch()
WaylandMonitor::onSurfaceRegisteredStatic
WaylandMonitor::onSurfaceRegistered:   <surf>
SurfaceManager::onSurfaceRegistered( <surf> )
WaylandController::createAnimation / WaylandAnimation::ctor
  setPosition( <surf>, 0, 0 )
  setSize( <surf>, 1920, 720 )
  setZOrder( <surf>,  1 )          <-- SHOW
  setPickingThreshold( <surf>, 0 )
  setOpacity( <surf>,  1 )         <-- SHOW
WaylandAnimation::dtor / WaylandIviShell::flush
SurfaceManager::triggered()  ->  SurfaceManager::sync()
WaylandController::createAnimation / WaylandAnimation::ctor
  setZOrder( <surf>, -1 )          <-- HIDE   (new animation object)
  setOpacity( <surf>,  0 )         <-- HIDE
WaylandAnimation::dtor / WaylandIviShell::flush
… WaylandIviShell::dispatch() -> onSurfaceUnregisteredStatic
WaylandMonitor::onSurfaceUnregistered <surf>
SurfaceManager::onSurfaceUnregistered( <surf> )
SurfaceManager::triggered() -> SurfaceManager::sync()
```

Counts and measured durations (same-process DLT timestamps, reliable):

| Run | register | show batch | hide batch | unregister | register→hide | register→unregister |
|---|---:|---:|---:|---:|---|---|
| slot 4 (diag) | 8 | 9 | 9 | 9 | 1.0 – 15.4 ms | 6.5 – 34.8 ms |
| slot 3 (verify) | 5 | 6 | 6 | 5 | 0.5 – 4.8 ms | 8.0 – 9.8 ms |

The extra show/hide batch in each run belongs to a registration that happened
before the traced window; the extra unregister in slot 4 is the tail of the
same. The widely quoted "~7 ms" is the first cycle (6.5 ms slot 4, 8.6 ms
slot 3). Cycles arrive in bursts (slot 4: three at `12:14:00.36–.49`, three at
`12:15:01.01–1.12`, two at `12:14:01.79–1.93`); absolute DLT times are **not** a
usable cadence because the mock CarInfo keeps re-setting the guest clock.

State after the burst: nothing. No zone, no visible surface, and the shipped
compositor keeps present-but-black output (see §5).

**What never appears anywhere in either log:** any other surface name (no
status-bar/notification/carousel/system-app/CarPlay surface), any
`SurfaceManager` zone/animation message beyond the above, `requestShow`,
`requestHide`, `sgnShowing`, `sgnHiding`, `sgnShowMainScreen`, `HMI_2115`,
`ScreenManager`/`ScreenManagerServer` traffic. `HMISystemApplication` and
`UIFwkMasterProcess` never create a surface at all.

## 4. Master / LUC / broker / status-line events

- `NAC_FULLOS_BROKER_MASTER owner=1 wait=1s` — the master owns `org.ovip.uifwk`
  and serves `/Public/Broker`.
- `NAC_FULLOS_BROKER_HMI hmi=<pid> internal_service=1 wait=2s` — the internal
  app's own well-known name is up; both processes map `libHmiCommon.so` and hold
  the QSF DB `QtServiceFramework_5.5_system.db` open (`DB_QSF present=1`).
- **`NAC_FULLOS_HMIAFKW_STATE internal=0 settings=0 com=0`** at *four* sample
  points across the session (`BEFORE`, `AFTER hmi-ready`, `AFTER groups`,
  `FINAL`) — `com.ovip.uifwk` never exposes
  `/com/ovip/afw/HmiAfwk/InternalAppInterface` or `…/SettingsInterface`.
  This is the missing adaptor publish documented in
  [`notes/RE-HMIAFKW.md` §5](../RE-HMIAFKW.md).
- `NAC_FULLOS_BROKER_CALL` (4+2, issued by the **diagnostic helper**
  `emulator-rt/guest/stock-overlay/broker.sh`, not by the app):
  `allocateBroker`, `sltStartSession(…, com.ovip.uifwk.internalApplicationService, b:1)`,
  `sltInitializationDone`, `setHMIInternalAppId`, then
  `sltAddStatusLineGroup(i:0, SETTINGS_0001_Group_TimeLogic_WHD.qml)` and
  `sltAddStatusLineGroup(i:1, SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml)`.
  `NAC_MOCK_BROKER_ROUND n=1 master_pid=0` replays the same four calls from the
  mock-vehicle helper (`/tmp/nac-hmi-master.pid` absent → `master_pid=0`).
- Result: `sgnShowStatusLineGroup(v,i,s)` is emitted **four times per group
  pair** (8 signals, identical in both runs). The first pairs carry
  `arg0=HMIInternalApplication` (helper-allocated ClientId); the last pair
  carries **`arg0=""` — an empty ClientId**, i.e. the master's
  `resendCachedStatusLineGroups` delivered the groups to a descriptor with no
  application id.
- `NAC_STATUSLINE_SHM`: the shipped `shared.hmicommon.syshmi.ovip` segment is
  `absent` at first read, then readable (`shmid`, 3213 B) with **all nine group
  records `flag=0 owner="" path=""`** and `absent` again at the final read. The
  shipped status-line shared memory never carried a group record in this lane.
- `NAC_SETTINGS_SHM state=write shmid=32769 avail=2 temp=185` — the
  SettingsSharedMemory inputs (temperature availability) were written; nothing
  consumed them into a rendered group.
- No LUC-side show command is observable: the LUC service
  (`ovip-sys-hmi-start-luc.service`, `org.ovip.uifwk.hmilc`) is active and the
  name is owned, but no `sltLUCEnable`, `sltAlive`, `sltMainScreenActive`,
  `sgnShowMainScreen`, `UIMP`/`WFAP`/`LUC` DLT record exists in either dump.

### 4.1 Why `NAC_FULLOS_STATUSLINE_ADD … UnknownInterface` happened

Not an HMI failure — a **probe shape mismatch**. The helper first introspects
`com.ovip.uifwk.internalApplicationService`. The shipped object
`/com/ovip/uifwk/internalApplicationService` really exports interface
`com.ovip.uifwk.internalApplicationService` with
`sltAddNotificationListItem`, `sltRemoveNotificationListItem(s)`,
`sltAddStatusLineGroup`, `sltRemoveStatusLineGroup(s)`,
`sltAddNotificationPanelGroup`, `sltRemoveNotificationPanelGroup(s)`,
`sltRequestShowFOMPopup`. There is **no `continental.services.IStatusLine`
interface**, and `/`, `/IStatusLine`, `/StatusLine` are not object paths, so all
four `internal_add` probes (`path=/` and
`path=/com/ovip/uifwk/internalApplicationService`, groups 0 and 1) answered
`org.freedesktop.DBus.Error.UnknownInterface`. The stock registration that does
exist is the broker signal pair the helper then used successfully
(`clientbroker.sltAddStatusLineGroup` → `sgnShowStatusLineGroup`), plus the
shipped SHM path — both of which stayed empty because the *app* never
registered (no ClientId, no QSF adaptor).

## 5. Errors / warnings / aborts (complete inventory, both runs)

Nothing from `HMIInternalApplication`, `HMISystemApplication`,
`UIFwkMasterProcess`, `SurfaceManager`, `DispMgrDaemon`,
`wayland-viv-compositor` or `dlt` crashed, aborted or logged an error: no
segfault/SIGABRT, no protocol error, no `wl_display` failure, no `libGAL`
undefined symbol. The diag run's loader trace shows the compositor
(`pid` 1838) loading `libwlxs-ivi`, `libwlxs-viv-output`, `libwlxs-xkb`,
`libwlxs-screenshooter`, `libwlxs-notify` and `calling init:
/tmp/nac/gal-shim/libGAL.so` cleanly.

| Count (slot 4 / slot 3) | Message |
|---:|---|
| 303 / 302 | `mxsfb 2400000.lcdif: mxs wait for vsync timeout` — one every 1.00 s, 33.9 s → 368.1 s (slot 4) / 31.3 s → 352.6 s (slot 3); the diag run also prints `MXCFB_WAIT_FOR_VSYNC: Timer expired` for 318 of them, the verify run for none |
| 6 / 6 | `bluetooth.service entered failed state` / `Triggering OnFailure= dependencies` (`status=1/FAILURE`, `start request repeated too quickly`) — no BT hardware |
| 5–6 / 6 | `Failed to enqueue OnFailure= job: Cannot assign requested address` |
| 1 / 1 | `[FAILED] Failed to set up automount Data-mnt\x2dwt.automount` (NAND-backed) |
| 1 / 1 | `Cannot add dependency vlow-*.service_{NAND,eMMC}* … ignoring: Invalid argument` (×6 variants) |
| 1 / 1 | `sh: /usr/bin/early-init.sh: not found`; `oip-ssw-pers-variant.sh exited with exit status 1` |
| 2 / 2 | `~DLT~ WARNING No application registered while trying to register ContextID PCL!/PCOM!`, `FIFO /tmp/dlt cannot be opened. Retrying later…` — dlt daemon races at start; the PCL/PCOM contexts lose their first records |
| 4 / 2 | `NAC_FULLOS_STATUSLINE_SHM_TIMEOUT` (slot 4: 3 × `read`, 1 × `write`; slot 3: 1 + 1) — the shipped status-line segment was not yet present/attachable at those samples |
| 2 / 2 each | `NAC_FULLOS_STATUSLINE_ADD … UnknownInterface` (see §4.1) |
| 3 / 3 | `mmc0: req failed (CMD5): -110, retrying…`; `imx-sdma … Timeout waiting for CH0 ready`; `caam_jr: probe … failed error -5`; `spi_imx 2018000.ecspi: cannot get the TX DMA channel!`; `imx_thermal: probe … -22` — the standing device-tree gaps (P1/P5 of [`native-stock-os-gaps-2026-12-12.md`](native-stock-os-gaps-2026-12-12.md)) |

Framebuffer result, both runs: 21 QMP captures each, every real `1920x720`
capture `nonblack=0`. `diag-01` (`640x480`, `nonblack=1044`) is QEMU's own
`Guest has not initialized the display (yet).` placeholder — do **not** read it
as guest output. `first_genuine_ui_frame=null`, `frames_lit=false`,
`rendering.verdict=frame-dimensions`, `input.verdict=no-claim`,
`input_causality.causal=false` (post-click delta 0 at the carousel centre
960,360).

`NAC_DISPMGR_*` shows the display manager healthy-but-idle: 4–5 samples,
`activating→active` sustained, `DisplayManager owner=1`, opens
`/dev/lvds_ts` and `/dev/ttymxc4`, and one thread permanently parked in
`wchan=lvds_wait_for_lflt_change` (plus `DRV_ioctl` waiters) — i.e. the
DisplayManager waits for LVDS line-flip events that the emulated panel never
generates.

## 6. Stock lane vs `run-real.sh` — boundary conditions only

`run-real.sh` reaches the carousel **because it does not enter this boundary**,
not because it patches apps: the rt lane exports `QT_QPA_PLATFORM=offscreen`,
masks `wayland.service` + `ovip-core-ssw-window-manager.service`
(`stock-overlay/mask.list`), starts every HMI process with `-platform offscreen`
and preloads `libNacStreamBridge.so` to ship QPA frames to the host stream. In
that lane there is no Wayland client, no ivi-shell, no zone, no `SurfaceManager`
admission and no `/dev/fb0`; QML content is rendered unconditionally by the
offscreen QPA, so `requestShow(HMI_2115)` and the HOME return are reachable.
The stock lane keeps the genuine chain, and the chain is where it stops.

Missing **hardware/bus/service/compositor-boundary** conditions, in the order
the timeline exposes them:

1. **HmiAfwk/QSF adaptor publish (bus boundary).** `org.ovip.uifwk` owns the
   name and `/Public/Broker` but never publishes
   `/com/ovip/afw/HmiAfwk/{InternalAppInterface,SettingsInterface}`
   (`internal=0 settings=0`, all four samples). Without it the shipped
   `GenericServiceClient::loadInterface` proxy is invalid, the app never gets a
   `ClientId`, `sgnShowStatusLineGroup` arrives with `arg0=""`, and the
   internal-app/status-line state machine cannot leave "not shown".
2. **Zone/screen admission (compositor boundary).** The app's `1920x720` ivi
   surface is registered and immediately re-hidden by `SurfaceManager`
   (`zOrder -1`, `opacity 0`) and destroyed 6–35 ms later, with no
   `requestShow`/`sgnShowMainScreen` ever issued. Nothing is admitted into a
   zone, so the compositor has no visible content to composite.
3. **Vivante output path (hardware boundary).** `/dev/galcore` is a stub node
   and the only output plugin in the rootfs is `libwlxs-viv-output.so`, driven
   here through the software `libGAL` (`nac_gal_soft2d`) shim. It does present
   (`FBIOPAN_DISPLAY`), but every pan then blocks on
   `MXCFB_WAIT_FOR_VSYNC`, which never fires: one timeout every 1.00 s from
   ≈31–34 s to the end of the run (302/303 in slot 3, 313 in slot 4). Even with
   visible content the output cadence is bounded at ≈1 fps.
4. **LVDS panel/display-on (hardware boundary).** DispMgrDaemon/DisplayManager
   are alive and own the bus, but a thread is stuck in
   `lvds_wait_for_lflt_change` and the panel state never advances, so no
   "display on" event exists to justify surfacing screens.
5. **NAND/eMMC + BT hardware (unchanged from the P0/P2/P4 gaps).**
   `Data-mnt\x2dwt.automount` fails, `bluetooth.service` fails 6×; neither is on
   the render path but both feed the failed-unit noise.
6. **App-side show trigger.** No LUC/NSM main-screen or carousel `requestShow`
   is generated anywhere; the only broker traffic is helper/mock replayed
   registration. On real hardware this step follows the adaptor publish of (1).

## 7. Answers

**(a) Why `1.2129.surfaces.zones.uifwk.ovip` unregisters after ≈7 ms.** The
surface is *not* killed by a crash: `SurfaceManager` (UISM) applies a full show
configuration (0,0 / 1920×720 / `zOrder 1` / `pickingThreshold 0` /
`opacity 1`), then — after its own `triggered()`/`sync()` pass — immediately
applies a hide configuration (`zOrder -1`, `opacity 0`) through a **second,
freshly constructed** `WaylandAnimation`, and the client destroys the surface
6.5–34.8 ms after registration (hide 0.5–15.4 ms after registration). The same
show-then-hide-then-destroy cycle repeats 8× (slot 4) / 5×+ (slot 3): the app
keeps recreating a window that is never admitted. The reason it is not admitted
is one level up: the internal app has no live HmiAfwk registration
(`internal=0 settings=0`, empty `ClientId`), so no `requestShow`/main-screen
state ever exists — the app's window is "up" only for the few ms of its own
bootstrap. The trace cannot separate "app asked to hide via its QIPC trigger"
from "manager rule hid it" because these dumps carry only the `UISM Surf`
context (see §8 for the discriminator).

**(b) Other surfaces.** None. Exactly one surface name exists per run (the
internal app's). `HMISystemApplication`, `UIFwkMasterProcess`, the status-line
groups, notifications and CarPlay never register a surface in either run, so no
status bar and no sidebars exist as wayland surfaces.

**(c) Carousel/sidebars via Master/LUC/broker.** No. Zero `requestShow`,
`sgnShowMainScreen`, `HMI_2115`, `ScreenManager` or LUC show traffic. The only
master interaction is helper-replayed `allocateBroker`/`sltStartSession`/
`sltInitializationDone`/`setHMIInternalAppId` + two `sltAddStatusLineGroup`
calls, which *do* make the master emit `sgnShowStatusLineGroup` for the two WHD
time/temperature groups — but with an empty `ClientId`, and the shipped
status-line SHM records stayed `flag=0 owner="" path=""`. The
`continental.services.IStatusLine`→`UnknownInterface` lines are the harness
probing a wrong interface/path on a service that exposes
`com.ovip.uifwk.internalApplicationService.sltAddStatusLineGroup` instead.

**(d) Top virtualization-boundary blockers.** (1) HmiAfwk/QSF adaptor publish on
`org.ovip.uifwk` (bus/service boundary). (2) Zone/screen admission of the app's
ivi surface — show→hide in single-digit ms with no show request
(compositor/ivi-shell boundary). (3) `MXCFB_WAIT_FOR_VSYNC`/`FBIOPAN_DISPLAY`
never completing (~1 s per pan, 300+ timeouts) on the shimmed Vivante output
path. (4) LVDS `lflt` wait in DispMgrDaemon — display never reaches "on".
Standing device-tree gaps (I2C-1 storm, NAND automount, BT, SPI DMA) follow.

## 8. Discriminators for the next run (no code change needed to decide)

1. Extend the DLT dump filter to keep the HMI's and UISM's other contexts
   (`WFAP`/`UIMP`/`LSES`/zones, `WaylandIviShell`, master `HMIMaster`) — that
   decides whether the hide is app-requested (QIPC trigger before
   `SurfaceManager::triggered()`) or manager-rule driven.
2. Sample the DisplayManager display state at the exact moment of a
   register/hide pair (`NAC_STOCK_DISPMGR_TRACE=1` already emits five samples)
   to test the "display off ⇒ hide" hypothesis.
3. Confirm the `org.ovip.uifwk` object list immediately after
   `NAC_FULLOS_BROKER_MASTER owner=1`, to place the adaptor publish failure
   before or after NSM mode 3 / LUC readiness.
4. Watch `/dev/fb0` pans (ioctl trace or a fb0 page counter) to prove whether
   the output plugin presents before or after the vsync timeout.
