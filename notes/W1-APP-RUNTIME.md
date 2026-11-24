# W1-APP-RUNTIME — Settings / Drive real-app bring-up

Status: **Settings and Drive PASS** (lead's logger `strlen` guard fixed the
stock SIGSEGV). Open item: status-line / HmiAfwk provider on the master.
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
2026-11-24/25, W1 (app-runtime).

## 1. Headline

W1 found that Settings and Drive did **not** wait for a missing service; both
shipped app processes died with **SIGSEGV** (rc=139). The fault was in the
logger path (`strlen`); the lead's guarded logger fix makes both apps PASS.
W1's remaining contribution is the master bring-up needed by the status line:

* the AFW ProfileManagement mock, started **before the master** and isolated
  from `app_services` (`NAC_RT_PROFILE_MOCK=1`), initializes the master while
  the carousel stays PASS;
* the exact typed `V:` ClientId broker sequence was delivered with the master
  up, but it does **not** publish `/com/ovip/afw/HmiAfwk/*`; that provider
  remains the closer's task.

### 1.1 Historical crash evidence (now fixed)

```
NAC_RT_APP_LAUNCH app=/usr/bin/ovip/Settings/SettingsApp
… AFW forged reply → pbuffer 1920x720 → broker calls …
Segmentation fault
NAC_RT_APP_EXIT=139
```

(`evidence/w1-lab-app-settings1..5`, `evidence/w1-lab-settings2`)

Drive died the same way, and earlier (`evidence/w1-lab-app-drive1`,
`…-drive2`). r33's "waits" was the launcher polling a dead process. The crash
PC/LR was not captured (libGAL overrides the SIGSEGV handler; see §5), but the
lead's logger `strlen` guard resolved the fault.

## 2. What is now proven working

### 2.1 The master initializes with the profile mock

The AFW extension that owns `com.ovip.afw.ProfileManagement` is not loaded in
the debug-AEC lane, so the shipped `libUserSwitchDetection.so` had no
`registerMe` target and `HMIMaster::onUserChangeDetected` never fired. The
mock (`emulator-rt/guest-src/nac_profile_mock.c`, always built as
`libNacProfileMock.so`) is started by `start_profile_mock()` in
`hmi-start.sh`, **immediately before** `UIFwkMasterProcess` and independently
of `NAC_RT_APP_SERVICES` (opt-in `NAC_RT_PROFILE_MOCK=1`).

Isolated result, combined lane with **stable defaults + the mock only**
(`NAC_RT_APP_SERVICES=0`, `NAC_RT_NSM_DRIVE=0`, carousel enabled),
`evidence/w1-profile-mock-isolated/`:

```
NAC_RT_PROFILE_MOCK_STARTED
NAC_RT_COMBINED_CAROUSEL_READY          <- carousel still PASS
NAC_MOCK_PROFILE_NAME_OWNED name=com.ovip.afw.ProfileManagement
NAC_MOCK_PROFILE_SERVICE_NAME rc=1 name=com.ovip.afw.ProfileManagementService
NAC_MOCK_PROFILE_REGISTER client=1 seat=0
NAC_MOCK_PROFILE_NOTIFY op=1 client=1 seat=0 user=1
NAC_MOCK_PROFILE_NOTIFY op=2 client=1 seat=0 user=1
W1V_MASTER wait=0                       <- org.ovip.uifwk is owned
```

So the mock alone initializes the master without the app_services/NSM-drive
block and **without breaking the carousel**. `00-carousel.png` and
`broker-probe.png` are saved. This is the enabler for the status-line work:
the default lane can use `NAC_RT_PROFILE_MOCK=1`.

### 2.2 The ClientBroker sequence and the ClientId wire form

`ClientIdentification::ClientId` marshals as a **struct with one QString**
(`operator>>` does `beginStructure` + `QString` + `endStructure`, libHmiCommon
@0x37590fcc). The `QDBusVariant` body is therefore `(s)`, not a plain string:
the earlier `v:s:HMIInternalApplication` sequence leaves the ClientId **empty**
(the varianted type must match), so the fact that
`/com/ovip/afw/HmiAfwk/*` stayed absent after that sequence was not a valid
test of the trigger. `libNacDbusCall.so` now supports the `V:` spec
(variant containing `(s)`) and accepts both `V:HMIInternalApplication` and
`V:s:HMIInternalApplication`.

The corrected probe sends with `V:s`:

```
allocateBroker            V:s:HMIInternalApplication
sltStartSession           V:s:HMIInternalApplication s:HmiSessionState
                          s:HmiSessionState b:1
sltInitializationDone     V:s:HMIInternalApplication
setHMIInternalAppId       V:s:HMIInternalApplication
sltLUCEnable
sltAlive                  V:s:HMIInternalApplication s:HmiSessionState
sltMainScreenActive       V:s:HMIInternalApplication s:HmiSessionState
sltAddStatusLineGroup     V:s:HMIInternalApplication i:0|1 s:qrc:/…WHD.qml
```

and then introspects `/com/ovip/afw/HmiAfwk/InternalAppInterface`. Evidence:
`evidence/w1-broker-combined/` (carousel captured, `V:` probe) and
`evidence/w1-broker-vs-app/` (app lane with `APP_SERVICES=1`/`NSM_DRIVE=1`).

Result of the focused `V:` boots: with the isolated profile mock the master
**is initialized** and the carousel stays ready (`W1V_MASTER wait=0`), and the
seven calls were delivered exactly as above (`W1V_CALL …
V:HMIInternalApplication`). Root introspection after the sequence still shows
only:

```
<node name="Public"/>
<node name="shutdownclient"/>
```

i.e. **no `com` node and no `/com/ovip/afw/HmiAfwk/InternalAppInterface` /
`/SettingsInterface`**. The correct typed ClientId (`(s)` struct, `V:`) is
therefore necessary but **not sufficient** to publish the QSFW objects; the
`v:s` comparison in the earlier master-up boot
(`evidence/w1-lab-app-settings1`) was also `com=0`. The provider path remains
the closer's task. Evidence: `evidence/w1-profile-mock-isolated/`
(carousel + probe PNGs, profile-mock log, root introspection),
`evidence/w1-broker-combined/`, `evidence/w1-broker-vs-app/`.

The hook `emulator-rt/guest/services.d/15-app-services.sh` carries this
sequence (opt-in, `NAC_W1_BROKER_HOOK=1`); the master provider itself remains
the closer's task.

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

## 6. Isolated profile-mock result (last focused boot)

`evidence/w1-profile-mock-isolated/` — combined lane, stable defaults + the
isolated mock only (`NAC_RT_APP_SERVICES=0`, `NAC_RT_NSM_DRIVE=0`,
`NAC_RT_PROFILE_MOCK=1`, carousel enabled):

* carousel **PASS** (`NAC_RT_COMBINED_CAROUSEL_READY`, `00-carousel.png`);
* `NAC_RT_PROFILE_MOCK_STARTED` before the master;
* `NAC_MOCK_PROFILE_NAME_OWNED`, `REGISTER client=1 seat=0`,
  `NOTIFY op=1 … user=1`, `NOTIFY op=2 … user=1`;
* `W1V_MASTER wait=0` → `org.ovip.uifwk` owned and master initialized;
* the seven `V:HMIInternalApplication` broker calls delivered;
* root introspection after the sequence still only
  `<node name="Public"/>` / `<node name="shutdownclient"/>` — **no `com`
  node**, no `/com/ovip/afw/HmiAfwk/{InternalApp,Settings}Interface`.

So the **isolated mock is sufficient to initialize the master without the
carousel regression** (enable `NAC_RT_PROFILE_MOCK=1`), but the typed ClientId
broker sequence is **not sufficient** to publish the QSFW objects; the
provider path remains with the closer.

Status-bar pixels in the same pair (`00-carousel.png` → `broker-probe.png`):
left sidebar 168,303 → 168,267 nonblack, right 167,624 → 167,624; the only
left-sidebar diff is a 65×25 px box at x=255..320, y=314..339 (`left-diff.png`),
not the top clock area; the centre changes to the post-init screen. Clock and
temperature text are therefore **not** claimed; crops are saved as
`left-carousel.png`, `left-probe.png`, `right-*.png`.

## 7. Honest status for M1

| Tile | Status |
|---|---|
| Settings | **PASS** after the lead's logger `strlen` guard (starts, master initialized, EGL pbuffer, owns `…SettingsHMI`, real frame) |
| Drive | **PASS** after the same guard (starts, owns `com.ovip.hmi.DriveService`, real frame) |
| Media / Phone | not modified; PASS in the lead's lane |

Open:
1. `/com/ovip/afw/HmiAfwk/*` publication on `org.ovip.uifwk` (closer); the
   typed `V:` ClientBroker sequence does not publish it (§2.2);
2. status-line clock/temperature groups need that provider.

## 8. Carousel regression note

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

## 9. Evidence index

* `evidence/w1-lab-app-settings1/` — master init + rc=139 + HmiAfwk oracle 0.
* `evidence/w1-lab-app-settings2..5/` — rc=139 repeats; settings3 has
  `NAC_RT_CRASH_HANDLER_ARMED`.
* `evidence/w1-lab-app-drive1/`, `…-drive2/` — Drive rc=139, owner=no.
* `evidence/w1-lab-settings2/` — combined-lane rc=139 + dependency names.
* `evidence/w1-lab-settings4/` — W2 broker-loop HMI death (pre-fix).
* `evidence/m1-diag1/` — earlier six-tile timeout with D-Bus trace.
