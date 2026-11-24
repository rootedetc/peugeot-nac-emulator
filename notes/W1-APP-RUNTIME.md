# W1-APP-RUNTIME — Settings / Drive real-app bring-up

Status: **in progress, 2026-11-24.** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

Owner: W1 (app-runtime). Files: `emulator-rt/guest/nac-tile-apps.sh`,
`emulator-rt/guest/hmi-start.sh`, `emulator-rt/guest/rt-start.sh`,
`tools/prepare_rt.py`, `emulator-rt/guest-src/nac_profile_mock.c`,
`tools/w1_app_lab.py`. No shipped binary/QML, firmware, NAND or SWL file is
modified.

## 1. What was wrong (evidence)

### 1.1 Settings does not wait — it SIGSEGVs

`evidence/w1-lab-settings2/console-final.log` (fresh combined boot, quiet
serial, no forged-reply interference) shows the launcher's own exit marker:

```
NAC_TILE_APP_LAUNCH tile=settings pid=2998 port=5558 bin=/usr/bin/ovip/Settings/SettingsApp
REGREPLY SENT ... appid=1 answered=4
NAC_TILE_APP_EXIT tile=settings rc=139
NAC_TILE_APP_DIED tile=settings bus=com.ovip.interHMI.Communication.SettingsHMI
```

`rc=139` = SIGSEGV. The app log ends after
`NAC_RT_HOOK_eglCreateWindowSurface` / `NAC_RT_PBUFFER_CREATED=1920x720`
(+ carinfo DateTime calls when `NAC_RT_DBUS_TRACE=1`), i.e. it dies inside the
`HMIApplicationMain` construction, before it registers
`com.ovip.interHMI.Communication.SettingsHMI`. This is why the earlier note
read it as "never owns its bus / never swaps".

The earlier r31 run used the minimal bridge build, which compiles the crash
reporter out; that is why no fault PC was captured there.

### 1.2 The master never initializes in the diagnostic lane

Boot-state dump (`W1_PS`, `W1_NAMES` in `evidence/w1-lab-settings2/console-final.log`):

* `UIFwkMasterProcess` is alive (pid 624, ~110 MB VSZ) but
  `NameHasOwner org.ovip.uifwk` = **false**. Only
  `org.ovip.uifwk.screenmanagerserver` and `org.ovip.uifwk.hmilc` (both owned
  by the HMI) are present.
* Therefore every app `ClientBroker` call
  (`org.ovip.uifwk /Public/Broker allocateBroker / sltStartSession`) gets
  `ServiceUnknown`, and the `com.ovip.afw.HmiAfwk.*Settings/CommandManager*`
  QSF proxies are invalid.
* Driving the public NSM API every 2 s (`SetApplicationMode 4`,
  `SetNodeState 3`, `SetNodeState 5`, `SetSessionState HmiSessionState 2`)
  for 240 s does **not** initialize the master
  (`NAC_RT_NSM_DRIVE_TIMEOUT attempts=120` in `evidence/w1-lab-settings2`).

The master's `sltHMIMasterInitialized` (the only place that registers
`org.ovip.uifwk` + `/Public/Broker`, RE-HMIAFKW §3) runs only from
`HMIMaster::onUserChangeDetected`, i.e. after the shipped
`ApplicationLifecycle`/`UserSwitchDetection` path delivers a human user. In
this lane the real `ApplicationFwkCore` (libAEC and its extensions) is
replaced by the documented debug registration-reply service, so the AFW
extension that owns `com.ovip.afw.ProfileManagement` is absent. The shipped
in-process plugin `libUserSwitchDetection.so` then has no D-Bus service to
`registerMe()` on, so the user-switch event never fires.

## 2. Changes made

### 2.1 `nac_profile_mock.c` (new, `emulator-rt/guest-src/`)

A small `-nostdlib` libdbus helper (same ABI pattern as `libNacRegReply.so`)
that owns the exact AFW surface the shipped plugin calls:

* bus `com.ovip.afw.ProfileManagement` (+ sibling alias
  `com.ovip.afw.ProfileManagementService`),
* path `/com/ovip/afw/ProfileManagement/ProfileManagementService`,
* interface
  `com.ovip.afw.ProfileManagement.ProfileManagementService.ProfileManagementServiceInterface`,
* methods `registerMe(s,i)` / `unregisterMe` / `stopped` / `confirm` (empty
  replies; `registerMe` records the client id + seat), and
* the stock `notifyClient(s clientId, i seat, i user, i operation)` signal with
  operation 1 (detected) and 2 (synchronized), seat 1, user 1.

Markers: `NAC_MOCK_PROFILE_NAME_OWNED`, `NAC_MOCK_PROFILE_REGISTER`,
`NAC_MOCK_PROFILE_NOTIFY`. It does not draw, replace QML or answer any app
show method. If the real AFW (or another owner) already owns the name, the
request fails and the mock exits (`NAC_MOCK_PROFILE_NAME_BUSY`).

It is started in `hmi-start.sh` from `app_services` **before** the master (and
only in the `app`/`combined` lanes, only when the debug AEC service is used).
The W2 vehicle/sensor hook is sourced there too (idempotent, pid file), so the
sensor names are up before the master and CarInfo initialise.

### 2.2 `hmi-start.sh`

* `app_services` (app/combined only): early W2 vehicle hook, sensor-framework
  fallback when the hook is absent, real persistence admin/cache, real
  `UserProfileManager`, and the profile mock. AudioManager/adapters are left to
  W3's hook; CEA is started on demand by the Drive tile (below), so they cannot
  race the HMI's first Qt/font initialisation.
* `nsm_drive`: bounded public-NSM drive (`SetApplicationMode` 4,
  `SetNodeState` 3/5, `SetSessionState HmiSessionState` 2) with
  `NAC_RT_NSM_DRIVE_MASTER_READY` / `_TIMEOUT` markers. Kept as a secondary
  trigger; the profile mock is the primary one. `NAC_RT_NSM_DRIVE=0` disables.
* Diagnostics: `/tmp/nac-tile-diag.env` carries `NAC_RT_DBUS_TRACE` /
  `NAC_RT_APP_QML_TRACE` / `NAC_RT_APP_QT_DEBUG` into the on-demand launcher
  (the extra.cmd shell does not inherit rt-start's environment).

### 2.3 `nac-tile-apps.sh`

* `diag [tile|all]`: read-only dump of `/proc/<pid>/wchan|syscall|status|stack|
  tasks|fd|maps` + full `ListNames` + `NameHasOwner` for the expected
  dependency names + the app log. Used for the live diagnostic boots.
* `NAC_TILE_DBUS_TRACE` / `NAC_TILE_QML_TRACE` / `NAC_TILE_QT_DEBUG` switches
  (default off; the v31 witness behaviour is unchanged).
* App exit is recorded in its own log and on the console:
  `NAC_TILE_APP_EXIT tile=... rc=...` (this is what exposed `rc=139`).
* `start_cea_stack` starts the real `CeaService`/`CeaClients` only when the
  Drive tile is requested.

### 2.4 `rt-start.sh`

* The carousel watcher now dumps the HMI log on HMI death
  (`NAC_RT_COMBINED_HMI_LOG_BEGIN/END`), which made the W2 broker-loop crash
  visible.
* The forged AEC reply is armed only when the debug AEC service is in use
  (`NAC_RT_AEC_DEBUG=1`); with `NAC_RT_AEC_DEBUG=0` the real
  `ApplicationFwkCore` owns that name.

### 2.5 `prepare_rt.py`

* Builds `libNacProfileMock.so`.
* Excludes W5's `emulator-rt/guest/stock-overlay` tree from the diagnostic
  initramfs (it is packed by `tools/stock_full_boot.py`; it contains symlinks
  the diagnostic newc packer cannot represent). Without this, every
  `prepare_rt.py` run failed after W5 added the overlay.

### 2.6 `tools/w1_app_lab.py` (new diagnostic harness)

One combined boot, no tile clicks: scripted guest commands run
`nac-tile-apps.sh start <tile>` and then `diag`/app-log/boot-state dumps.
Commands are split into short lines because the extra.cmd UART channel
mangles multi-thousand-character lines. Not an acceptance witness.

## 3. Evidence

* `evidence/w1-lab-settings2/` — Settings exit rc=139, master uninitialized,
  `NAC_RT_NSM_DRIVE_TIMEOUT`, dependency name list.
* `evidence/m1-diag1/` — six-tile witness run that reproduced the earlier
  timeout with the D-Bus trace on.
* `evidence/w1-lab-settings4/` — aborted boot: W2's unbounded broker loop
  (`NAC_MOCK_BROKER_ROUND n=8x`) crashed the HMI before the carousel
  (`NAC_RT_COMBINED_HMI_DIED`); W2 bounded the loop in
  `emulator-rt/guest-src/nac_mock_vehicle.c` (`g_broker_max_rounds`,
  `NAC_MOCK_BROKER_GATE`).
* `evidence/w1-lab-app-settings1/` — app lane with the profile mock: the master
  **initializes** (`NAC_RT_NSM_DRIVE_MASTER_READY attempts=27`,
  `NAC_RT_MASTER_READY_FOR_APP`), SettingsApp starts, registers with the
  forged AFW reply, calls the broker (allocate/startSession/init/setid/LUC/
  groups, then sltAlive/sltRegisterInputCommand) and exits **rc=139**
  (SIGSEGV) before owning `…SettingsHMI`. Exact `NAC_W1_BROKER` sequence and
  the introspection oracle are in `console-final.log`:
  `NAC_W1_HMIAFWK_NODE com=0 internalapp=0 settings=0` — the broker sequence
  alone does **not** publish the HmiAfwk objects (handed to the closer).
* `evidence/w1-lab-app-drive1/` — app lane, DriveApplication: also
  `NAC_RT_APP_EXIT=139`, `owner=com.ovip.hmi.DriveService no`, and **no**
  `NAC_RT_PBUFFER_CREATED`/`NAC_DBUS_CALL` before the fault, i.e. Drive dies
  earlier than Settings (static/ctor phase).

## 4. Crash capture

`libNacStreamBridge.so` carries a crash reporter only in non-minimal builds,
and the shared `rt.cpio.gz` is frequently rebuilt with `NAC_RT_MINIMAL=1`, so
the first app-lane boots only showed the shell's `Segmentation fault`.
`emulator-rt/guest-src/nac_crash.c` (new, always built as `libNacCrash.so`) is
preloaded alongside the bridge for app/tile processes and prints:

```
NAC_RT_CRASH sig=11 pc=... lr=... sp=... fault=...
NAC_RT_CRASH pc_sym=<symbol>+0x.. in <library>
NAC_RT_CRASH_LR sym=<symbol>+0x.. in <library>
```

plus `NAC_RT_CRASH_HANDLER_ARMED` at load. No shipped file is touched.

## 4. Still blocking / next boot

The Settings SIGSEGV PC is not yet captured: every boot after the crash handler
was rebuilt either lost the HMI (W2 loop) or was queued behind another agent's
QEMU. `libNacStreamBridge.so` now prints
`NAC_RT_CRASH sig=11 pc=... lr=... sp=... fault=... pc_sym=... in ...`
(non-minimal build), so the next fresh boot with `NAC_RT_LOGGER=1` will name the
crashing library and offset.

Drive has not been re-run since the mock/master work; r33 is the last state
(app starts, EGL pbuffer, no bus ownership, no swap). Its `/ODriveHMIService`
show path is already verified in the launcher.

Regression status: Media and Phone are untouched by these paths; the final
acceptance run must re-check them in the same boot.
