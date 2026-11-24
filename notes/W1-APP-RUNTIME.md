# W1-APP-RUNTIME — Settings / Drive real-app bring-up

Status: **blocked on a stock app SIGSEGV; M1 not achieved.**
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
2026-11-24, W1 (app-runtime).

## 1. Headline

Settings and Drive do **not** wait for a missing service. Both shipped app
processes die with **SIGSEGV**:

```
NAC_RT_APP_LAUNCH app=/usr/bin/ovip/Settings/SettingsApp
… (AFW forged reply, broker calls) …
Segmentation fault
NAC_RT_APP_EXIT=139
```

(`evidence/w1-lab-app-settings1..5`, `evidence/w1-lab-settings2`)

Drive dies the same way, and earlier: `NAC_RT_APP_EXIT=139`,
`owner=com.ovip.hmi.DriveService no`, with **no** `NAC_RT_PBUFFER_CREATED`
and no `NAC_DBUS_CALL` before the fault (`evidence/w1-lab-app-drive1`,
`…-drive2`). r33's "waits" was the launcher polling a dead/zombie process.

The exact crash PC/LR is **not captured** (see §5). That is the remaining
diagnostic gap.

## 2. What is now proven working

### 2.1 The master initializes with the profile mock

The AFW extension that owns `com.ovip.afw.ProfileManagement` is not loaded in
the debug-AEC lane, so the shipped `libUserSwitchDetection.so` had no
`registerMe` target and `HMIMaster::onUserChangeDetected` never fired. With
`emulator-rt/guest-src/nac_profile_mock.c` (always built as
`libNacProfileMock.so`, started by `hmi-start.sh` before the master) the
master reaches its initialized state:

```
NAC_RT_PROFILE_MOCK_STARTED
NAC_RT_NSM_DRIVE_MASTER_READY attempts=27
NAC_RT_MASTER_READY_FOR_APP
```

(`evidence/w1-lab-app-settings1/console-final.log`). Before the mock the same
boot ended in `NAC_RT_NSM_DRIVE_TIMEOUT attempts=120` and
`NameHasOwner org.ovip.uifwk` = false.

The mock owns `com.ovip.afw.ProfileManagement` (+ the
`…ProfileManagementService` alias), path
`/com/ovip/afw/ProfileManagement/ProfileManagementService`, iface
`com.ovip.afw.ProfileManagement.ProfileManagementService.ProfileManagementServiceInterface`,
answers `registerMe`/`unregisterMe`/`stopped`/`confirm` and emits the stock
`notifyClient(s clientId, i seat, i user, i operation)` signal with operation
1 (detected) and 2 (synchronized), seat 1, user 1. Markers:
`NAC_MOCK_PROFILE_*`.

### 2.2 The exact ClientBroker sequence does not publish HmiAfwk

With the master initialized, the hook
`emulator-rt/guest/services.d/15-app-services.sh` (opt-in,
`NAC_W1_BROKER_HOOK=1`) sent the shipped order:

```
allocateBroker            v:s:HMIInternalApplication
sltStartSession           v:s:HMIInternalApplication s:HmiSessionState
                          s:HmiSessionState b:1
sltInitializationDone     v:s:HMIInternalApplication
setHMIInternalAppId       v:s:HMIInternalApplication
sltLUCEnable
sltAlive                  v:s:HMIInternalApplication s:HmiSessionState
sltMainScreenActive       v:s:HMIInternalApplication s:HmiSessionState
sltAddStatusLineGroup     v:s:HMIInternalApplication i:0|1 s:qrc:/…WHD.qml
```

Every call was delivered (`NAC_W1_BROKER_CALL`), but the introspection oracle
stayed negative:

```
NAC_W1_HMIAFWK_NODE com=0 internalapp=0 settings=0
NAC_W1_HMIAFWK_PENDING stage=after-sequence
```

So the broker sequence alone is **not** the HmiAfwk publisher. That work is
owned by the closer (master provider); W1's hook is left as the opt-in A/B
probe and is **not** part of the default lane.

### 2.3 Services started for the app lane

`hmi-start.sh` `app_services` (app/combined only) now starts, before the
master/apps:

* W2 vehicle/sensor hook (idempotent, sourced early; owns
  `com.contiautomotive.sensor` / `.sensorserver`, serves the real
  `ISensorServer`/`ISensorConnection` and feeds CarInfo/NAC clock),
* persistence admin + cache (`pers_admin_svc`, `ssw_pers_cache_svc`),
* `UserProfileManager`,
* the AFW ProfileManagement mock,
* on demand by the Drive tile: `CeaService` + `CeaClients`
  (`start_cea_stack` in `nac-tile-apps.sh`, so they cannot race the HMI's
  first Qt/font init).

Already started by the status-bar lane: `date-and-time`, `CarInfo`,
`HMISystemApplication` (and the offscreen Settings app is skipped in the
combined lane). W3's hook supplies PulseAudio/AudioManager/adapters; W4's hook
supplies the nav/net mocks.

## 3. Exact observed app sequence (Settings, app lane)

```
NAC_RT_APP_LAUNCH app=/usr/bin/ovip/Settings/SettingsApp
NAC_RT_CRASH_HANDLER_ARMED           (when the diagnostic preload loaded)
NAC_RT_HOOK_eglCreateWindowSurface
NAC_RT_PBUFFER_CALL=1920x720 screen=0
NAC_RT_PBUFFER_CREATED=1920x720 screen=0
NAC_DBUS_CALL … com.contiautomotive.sensor …getSockAddress
NAC_DBUS_CALL … com.ovip.afw.ApplicationExecutionControl …onRegisterApplication
   REGREPLY SENT … appid=1
NAC_DBUS_CALL … org.ovip.uifwk /Public/Broker allocateBroker
NAC_DBUS_CALL … sltStartSession
NAC_DBUS_CALL … sltInitializationDone
NAC_DBUS_CALL … SetNameOwner/NameHasOwner (QSF watchers)
NAC_DBUS_CALL … allocateBroker/sltStartSession (second client)
NAC_DBUS_CALL … sltAlive / sltRegisterInputCommand
Segmentation fault
NAC_RT_APP_EXIT=139
```

The app never reaches `com.ovip.interHMI.Communication.SettingsHMI` ownership
nor a swap. The fault is inside the `HMIApplicationMain` construction
(after the EGL pbuffer and the date/time handler creation), not in the tile
show path.

## 4. Changes in the W1 tree

* `emulator-rt/guest-src/nac_profile_mock.c` (+ `build_profile_mock()` in
  `tools/prepare_rt.py`) — AFW ProfileManagement/user-switch mock (see §2.1).
* `emulator-rt/guest/services.d/15-app-services.sh` — opt-in
  (`NAC_W1_BROKER_HOOK=1`) bounded ClientBroker A/B probe and HmiAfwk
  introspection oracle (`NAC_W1_BROKER_*`, `NAC_W1_HMIAFWK_*`).
* `emulator-rt/guest/hmi-start.sh` — `app_services` (early W2 hook,
  persistence, profile manager, profile mock), bounded public-NSM drive
  (`NAC_RT_NSM_DRIVE_MASTER_READY/_TIMEOUT`), `/tmp/nac-tile-diag.env` trace
  knobs, HMI death log dump marker.
* `emulator-rt/guest/nac-tile-apps.sh` — `diag [tile|all]` (read-only
  `/proc`/bus dump), `NAC_TILE_APP_EXIT tile=… rc=…`, per-tile D-Bus/QML trace
  knobs, `start_cea_stack` for Drive.
* `emulator-rt/guest/rt-start.sh` — HMI-death log dump in the carousel
  watcher; forged AEC reply only when `NAC_RT_AEC_DEBUG=1`; app preload list.
* `emulator-rt/guest-src/nac_crash.c` — always-built diagnostic crash reporter
  (`libNacCrash.so`), **opt-in** preload (`NAC_RT_CRASH_PRELOAD=1`) so the
  default lane is unaffected.
* `tools/w1_app_lab.py` — one-boot app/combined diagnostic harness (not an
  acceptance witness); HMI/carousel-timeout log dumps.
* `tools/prepare_rt.py` — builds the profile mock and crash lib; excludes
  W5's `stock-overlay` from the diagnostic initrd (it is packed by
  `tools/stock_full_boot.py`; its symlinks made every build fail).

## 5. Why the crash PC/LR is not captured yet

`libNacStreamBridge.so` includes a crash reporter only in non-minimal builds,
and the shared `rt.cpio.gz` is frequently rebuilt with `NAC_RT_MINIMAL=1`.
The always-built `libNacCrash.so` solves the build-mode dependency, but in the
last app-lane boots the app dies **before** either preload's constructor
output, and in the boot where the reporter was armed
(`NAC_RT_CRASH_HANDLER_ARMED`, `evidence/w1-lab-app-settings3`) the stock
`libGAL.so` SIGSEGV handler replaced it (`libGAL` strings:
`gcoOS_AddSignalHandler`, "Process got signal (%d)…") and the shell's
`Segmentation fault` was the only output. A final attempt with an
`eglCreateWindowSurface` re-install hook
(`NAC_RT_CRASH_PRELOAD=1`, crash lib first in `LD_PRELOAD`) did not get the
lib loaded before the fault in that boot.

Two ways to finish this diagnosis (not run here; the acceptance lane must not
be disturbed):
1. run the same app under a tiny `ptrace` supervisor (fork/PTRACE_CONT, on
   SIGSEGV read `PTRACE_GETREGS` → PC/LR/SP; no in-process handler can be
   overridden), or
2. enable the guest coredump (`ulimit -c unlimited`, `core_pattern`) and read
   `NT_PRSTATUS` from the ARM core.

## 6. Honest status for M1

| Tile | Status |
|---|---|
| Settings | starts, master initialized, EGL pbuffer created, registers with AFW, broker calls delivered, then **SIGSEGV rc=139**; never owns `…SettingsHMI`, no swap |
| Drive | starts, **SIGSEGV rc=139 before EGL/D-Bus hooks**; no bus ownership, no swap |
| Media / Phone | not modified; baseline/Media with the other hooks passes (lead's lane) |

Blocks:
1. the Settings/Drive SIGSEGV (PC/LR still needed);
2. `/com/ovip/afw/HmiAfwk/*` publication on `org.ovip.uifwk` (closer).

## 7. Carousel regression note

The combined-lane `NAC_RT_COMBINED_CAROUSEL_TIMEOUT` appeared after W2's
broker round and the W1 app-services/NSM additions. The 15-broker hook is
opt-in, so it is not active in the baseline. Remaining suspects are the NSM
drive (`SetNodeState 5`) and the profile-mock user switch, which can make the
master/HMI leave the carousel-test state before `carousel_capture_window`.
A/B flags for the next combined boot (one variable at a time):
`NAC_RT_APP_SERVICES=0`, `NAC_RT_NSM_DRIVE=0`, `NAC_MOCK_BROKER=0`,
`NAC_RT_PROFILE_MOCK=0`. `tools/w1_app_lab.py` with `W1_NO_APP=1` finishes as
soon as the carousel marker appears (or dumps `/tmp/nac-combined-hmi.log` on
`NAC_RT_COMBINED_CAROUSEL_TIMEOUT`).

## 8. Evidence index

* `evidence/w1-lab-app-settings1/` — master init + rc=139 + HmiAfwk oracle 0.
* `evidence/w1-lab-app-settings2..5/` — rc=139 repeats; settings3 has
  `NAC_RT_CRASH_HANDLER_ARMED`.
* `evidence/w1-lab-app-drive1/`, `…-drive2/` — Drive rc=139, owner=no.
* `evidence/w1-lab-settings2/` — combined-lane rc=139 + dependency names.
* `evidence/w1-lab-settings4/` — W2 broker-loop HMI death (pre-fix).
* `evidence/m1-diag1/` — earlier six-tile timeout with D-Bus trace.
