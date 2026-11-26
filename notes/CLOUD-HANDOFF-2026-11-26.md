> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# CLOUD HANDOFF — 2026-11-26 (main)

Owner-authorized work on a **private** repo. `vehicle_tested=false`,
`installable=false`, `installability_verified=false`. Never claim on-car or
flashable proof. Do not edit shipped firmware/QML/binary bytes; mocks may only
provide data/services. QEMU is `snapshot=on`, rootfs read-only, one QEMU
globally via `sh tools/qemu_gate.sh`.

**Read in this order, then start Task A immediately (do not read the whole
repo first):**

1. `notes/LOCAL-CONTINUE-2026-11-25.md` — what was verified/refuted in the last
   sessions, exact evidence paths, dead ends. This supersedes older cloud notes.
2. `notes/ACTIVE-GOALS.md` — goal board.
3. Only when needed: `notes/END-TO-END-STATUS.md`, `ASSETS.md`, `FIRMWARE.md`.

Work in 30–60 minute cycles: pick one concrete task → change → real gated boot →
save evidence → commit/push `main` → update the board. Do not idle, do not stop
at a single obstacle, do not ask the owner. If a task is impossible in your
sandbox, record the exact blocker and move to the next task.

## Verified state on the owner's Mac (do not re-litigate)

- Diagnostic six-tile **strict** witness: **4/6 PASS** — media 10,712 px, phone
  11,904 px, settings 33,786 px, drive 22,428 px (`evidence/w6-six-tile-1`).
  Apps/Nav FAIL (0 pixels, `shm.screens` slots=0).
- Stock systemd lane: **PASS**, 0 failed units, stream + frames, sidebars
  attach; clock/temperature text still empty (`evidence/w6-stock-stable2`).
- Statusline shared-memory helper bug fixed: `shared.hmicommon.syshmi.ovip`
  **exists**; Qt keyfile is
  `/tmp/qipc_sharedmemory_sharedhmicommonsyshmiovip7c15d0dc6a4931bcbf4b1f7fa15bd4799f61772c`;
  group records write/read. The earlier "absent" conclusion was a helper key bug.
- SMP: default `NAC_RT_SMP=1` is faster on the Mac (carousel 60.4 s) than
  `NAC_RT_SMP=4` (79.2 s). **Do not change the default.**
- Witness HOME is strict: a rejected NACI push does not count as HOME.
  `NAC_TILE_HOST_HOME=1` is lab-only — do not use it for acceptance runs.

## Dead ends — DO NOT RETRY

- `QQuickWindow::grabWindow()` (status bars): crashes
  `HMIInternalApplication` from `eglSwapBuffers`, `afterRendering` and the
  `sendPostedEvents` hook (`evidence/w6-stock-grab4/6`). Leave
  `NAC_RT_GRAB_STATUSLINE` off.
- `XGetImage()` on the Xvfb root while the EGL HMI is live: blocks forever
  (`evidence/w6-x11-*`). The opt-in `NAC_RT_X11_GRAB/STREAM` path stays off.
- `NAC_RT_NSM_DRIVE=1`: master never owns `org.ovip.uifwk`. Off.
- Calling public NSM setters (`SetApplicationMode/SetNodeState/
  SetSessionState`) does not produce `sgnShowMainScreen`. Off.

## TASK A (top priority): finish the systemd1 Manager shim → Apps/Nav

Why: the real `systemd --user` segfaults on the 3.10 kernel, so the stock Node
Startup Controller cannot start its `luc@` units and never drives NSM to LUC
registration. The master consequently never emits `sgnShowMainScreen`, so
Internet/Navigation never register a screen (`shm.screens.uifwk.ovip` slots=0).

Existing work to continue (already on main):
- `emulator-rt/guest-src/nac_systemd_shim.c` → builds
  `/tmp/nac/libNacSystemdShim.so`; started by `emulator-rt/guest/hmi-start.sh`
  when `NAC_RT_SYSTEMD_SHIM=1`. It owns `org.freedesktop.systemd1` and answers
  Manager `Subscribe`, `StartUnit`, `StopUnit`, `GetUnit`, `GetUnitFileState`.
- Observed: shim owns the name, stock NSC reaches `Manager.Subscribe` and then
  stops (`evidence/w6-apps-shim2`, `evidence/w6-lucprobe2`).

### DO THIS (concrete)

1. NSC's own strings show exactly what it uses: `StartUnit`, `StopUnit`,
   `GetUnit`, `Subscribe`, `Unsubscribe`, `JobRemoved`, `PropertiesChanged`
   (`node-startup-controller` binary in
   `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/
   node-startup-controller-1/`). Extend the shim:
   - after replying to `StartUnit`, **emit `JobRemoved(u id, o job,
     s unit, s result)`** with `result="done"` on `/org/freedesktop/systemd1`
     (NSC waits for it);
   - register a unit object path per unit (e.g.
     `/org/freedesktop/systemd1/unit/<escaped>`) and answer
     `org.freedesktop.DBus.Properties.GetAll` with at least
     `LoadState="loaded"`, `ActiveState="active"`, `SubState="running"`,
     `UnitFileState="enabled"`;
   - answer `GetUnit`/`LoadUnit` with that object path, `Subscribe`/
     `Unsubscribe` with an empty reply, `StopUnit`/`RestartUnit` like StartUnit;
   - `StartUnit` on `luc@<instance>.service` must execute
     `/lib/systemd/system/cgroups/luc-client.sh <instance>` (already does).
   - Log every call to stderr; the hook `services.d/98-luc-probe.sh`
     (`NAC_RT_LUC_PROBE=1`) prints `/tmp/nac-hmi-systemdshim.log`,
     `/tmp/nac-hmi-master.log`, `/tmp/nac-hmi-nsc.log` and NSM introspection.
2. Test loop (one boot ≈ 2–4 min on the Mac):
   ```sh
   NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py     # after guest source edits
   NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1 SIX_TILES=apps \
     SIX_EVIDENCE=evidence/<new-label> SIX_APP_WAIT=240 SIX_DEADLINE=900 \
     SIX_TILE_RETRIES=0 SIX_DIAG=1 \
     sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
   ```
   Read `evidence/<new-label>/console-final-end.log`.
3. **Task A acceptance (all must be observed in one boot):**
   - shim log shows `StartUnit` for a `luc@...service`;
   - master log shows `[NSMWrapper::LifecycleRequest()]` and/or
     `sgnBeginLUCRegistration`;
   - bus shows `sgnShowMainScreen` for the app (`libNacSignalSniff` or
     master log);
   - `shm.screens.uifwk.ovip` has an `INTERNET_` slot > 0;
   - witness reports `SIX apps open pixels>2000` with a saved PNG and a stream;
   - same for `SIX_TILES=nav` (NavigationApp), then run the full six-tile
     witness and commit the evidence.
4. If StartUnit still never comes, capture what NSC is waiting on: run
   `dbus-send --system --print-reply --dest=org.genivi.NodeStateManager
   /org/genivi/NodeStateManager/Consumer
   org.genivi.NodeStateManager.Consumer.GetNodeState` and compare with the
   stock NSC state machine; inspect `luc_starter_*` strings and the
   `/etc/node-startup-controller` config in the rootfs.

## TASK B (only if Task A is moving or blocked): statusline clock/temp

Root cause: under `minimalegl` all `QQuickWindow`s share one EGL surface, so
the WHD sidebar windows never get an `afterRendering` pass and their swap
readback is black; `grabWindow()` is fatal (see dead ends). The real status-bar
QML is in the rootfs UI data:
`media/datastore/ui/HMIApplications/UIFramework/UIFwkApplications/
HMIInternalApplication/qml/StatusBar/*.qml` (inside
`emulator-rt/guest/assets/ui-app-data-resource.tar.gz`), and the time group text
binds `GroupProviderApi.groupStatusLineTime` + `StatusLineApi.isTimeGroupVisible`.

Concrete experiments (pick one per cycle, record evidence):
1. Boot the HMI with `QT_QPA_PLATFORM=offscreen` (plugin exists) instead of
   `minimalegl` (add an opt-in launch knob in `rt-start.sh`/stock variant).
   Check markers `NAC_HMI_TRACE schedule stock carousel`,
   `NAC_RT_STATUSBAR_ATTACH`, and whether per-window `afterRendering` now fires
   and whether a safe `grabWindow` there produces real sidebar pixels.
2. Alternatively use the diagnostic fact that the diagnostic-lane RW sidebar
   *did* grab once (`evidence/w6-grab3` showed a real status-bar icon in the
   frame): find what made that boot different (timing/attach order) and make it
   deterministic, without the crash paths above.
3. Acceptance: a stock-lane PNG where the WHD sidebars show the real clock
   (`HH:MM`) and outside temperature text from the stock QML; no emulator-drawn
   UI. If impossible, write the exact blocker + evidence and stop; do not fake.

## TASK C (always): keep acceptance and docs honest

- After guest source edits: `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`.
- Stock lane check:
  ```sh
  NAC_FULLOS_QUIET=1 python3 tools/stock_full_boot.py --with-display \
    --timeout 1200 --frame-wait 240 --evidence evidence/<new-label>
  ```
  Require `NAC_FULLOS_REPORT_DONE` and `NAC_FULLOS_FAILED_COUNT n=0`.
- A PASS needs markers + stream + non-black PNG + HOME return. Never claim from
  a marker or a launch command.
- Update `notes/ACTIVE-GOALS.md` and `notes/END-TO-END-STATUS.md` with the real
  matrix after each cycle, and commit/push `main`.

## Quick command reference

```sh
sh tools/check_host.sh
SIX_TILES=settings sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
SIX_TILES=apps SIX_APP_WAIT=240 SIX_DEADLINE=900 SIX_TILE_RETRIES=0 \
  SIX_DIAG=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
python3 tools/stock_full_boot.py --with-display --timeout 1200
python3 tools/bench_boot.py --label <label> --env NAC_RT_SMP=1
```

Evidence lives under `evidence/`; use a new directory per boot. Commit every
cycle. Do not leave QEMU running (`sh tools/qemu_gate.sh` enforces one).

## Addendum — 2026-11-26 22:15 (live root-agent state)

Read this before re-running the old P0 list; it supersedes the Apps/Nav and
status-line diagnoses below.

### Apps — real Internet frame now opens (corrected RCT path + W1-once)

The empty RCT was not enough; the corrected **shared-public** path is the fix.
For `ldbid==0` the PCL build in `get_resource_cfg_table()` opens
`/Data/mnt-wt/<app>/shared_public/resource-table-cfg.itz` (GOT
`gLinkedSharedPublicWtPath`), not `<app>/shared/public/...`. Seeding the
generated RCT (`tools/make_rct_fixture.py`: real `LocalDB` schema + the 212-byte
`PersistenceConfigurationKey_s` rows, including `ERG_OVIP_HMI_LAST_APP_ID`)
there makes the stock write succeed:

```
UPer: CPersistence::CKey::save(QString: HmiSessionState ): TRUE
```

The `_VALID` bool key row is in the latest fixture revision
(`79f8be3`). The W1 broker background loop was resetting the descriptor type;
`NAC_W1_ONCE=1` keeps the type-1/2 descriptor stable, so
`ClientBroker::sltMainScreenActive` reaches `writeLastUserContext`,
`mRequestedAppId` becomes `ovip-sys-conn-internet-app.service`, the app's
`sltAlive` matches, and `sgnShowMainScreen` runs.

**Result:** `evidence/w6-app-lucshow-6/01-apps-open.png` is the real
`InternetApplication` OPTIONS screen (4,316 px) on the apps stream. The witness
summary is `open=true, home=false`: the HOME NACI click was rejected and focus
stayed on the app, so this is **not** a strict tile PASS yet. The same path is
the lead for Navigation (`navapp.service`). The RCT fixture is synthetic factory data, not a
stock-flow proof; vendor `PSA_NAC_WAVE2_ALL_ResourceInstallation.tar.gz` /
`genivi-pers_4096.ubifs.fsn` remain the stock source. The PCL decompile is in
`decomp/pcl-all.c` / `decomp/pcl-rct.c` (local RE dumps, not tracked).

### HmiAfwk — the master init chain is the blocker, not the broker wire form

The typed `V:s:HMIInternalApplication` broker sequence, the profile mock, and
the LUC/systemd-shim stack all run, but the master still exposes only
`/Public` + `/shutdownclient`. `HMIMaster::onUserChangeDetected()` (the trigger
for `sltHMIMasterInitialized` and the HmiAfwk QSF publication) depends on the
user-switch path, not on the broker calls. The profile mock initializes the
master but does not produce the missing provider. W1/HmiAfwk remains the
linchpin for Apps/Nav and for the status-line `IInternalApp`/`ISettings` data.

### Status line — real group-state result, and the composition experiment

Stock lane is **PASS** again after the safe group-dump fix:
`evidence/m5-20261126-220118` — `REPORT_DONE`, 0 failed units, frames, both
sidebars attach. The new group probe (external/root-agent code) shows:

- temperature GroupLoader: `group=0x... item=0x...` — **loaded**;
- time GroupLoader: `group=(nil)` — the provider returned no time group;
- climate/geolocation loaders: `group=(nil)`;
- the sidebar windows themselves are still not composited; the stock frames
  contain only the blue sidebar art.

`libNacStreamBridge` now has an opt-in `NAC_RT_STATUSBAR_REPARENT=1`: on real
WHD status-bar attach it reparents the stock QML item under the carousel
window content item at x=0/1600, z=1000 (pixels are still the shipped QML; only
the missing winston placement is supplied). A settings tile with the option
active is a strict PASS (`evidence/w6-statusline-reparent1`) and the HMI stays
alive. Stock-lane reparent run is **PASS** with 0 failed units
(`evidence/w6-statusline-reparent-stock1`): both `NAC_RT_STATUSBAR_REPARENT`
lines fire, and the temperature GroupLoader is real/visible
(`group=0x... item=0x... item_vis=1 size=150x85`). The first run's stream
stopped at `seq6` with one compose frame because the carousel window was idle
after the attach; the working tree now calls `QQuickWindow::update()` on the
carousel window after the reparent (built into the current bridge, not yet
committed). A second stock proof (`w6-statusline-reparent-stock2`) was
terminated by the root agent's `pkill -f stock_full_boot.py` while it queued
behind the Apps run; do not treat it as a result.

**Grab warning:** do not add `hmi_grab_statusbars()` to the attach hook. The
`grabWindow()` path has crashed this HMI in every render-thread context tried
(`w6-stock-grab4/6`); `setParentItem` + immediate grab also crashed
(`evidence/m5-20261126-222757`, SIGSEGV in HMIInternalApplication). The
reparent + window update is the safe route; still no clock/temp pixels.

### Status line — the real blocker is the group item's window

The W5 subagent's stock run (`evidence/m5-20261126-221017`) proves the stock
data path is live even without the remote HmiAfwk objects:

- QSF inside the HMI resolves `InternalAppInterface`, `SettingsInterface`,
  `carinfo.DateTime` with `error=0`;
- the master emits `sgnShowStatusLineGroup` with the real
  `V:s:HMIInternalApplication` ClientId for groups 0/1;
- `NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1`,
  `NAC_SETTINGS_SHM state=write ... temp=185`;
- the WHD temperature GroupLoader is real/visible 150x85.

Why the sidebars are still black at the top: the loaded temperature **group
item's `QQuickItem::window()` is the main HMI window, not the attached WHD
sidebar QQuickWindow** (e.g. item window `0x296f6b8` vs sidebar window
`0x2a48330`). The sidebar grab/composite therefore never includes the item.
Separately, the **clock group lives in the 800x55 center
`ScreenUILogicZ5.qml`**, not in the L/R `LWHDScreenUILogicZ5.qml`; this bridge
only asks for `STATUSBAR_LEFT`/`STATUSBAR_RIGHT`, so the center status bar is
never shown/captured. Next fix: parent/attach the loaded group item into the
WHD sidebar QQuickWindow **before** any grab (no grabWindow in the render
thread), or show and capture the real center status-bar screen. The stock group
QML and data providers are already live; do not fake the text.

**Safety:** never call an arbitrary QML vtable slot for the group dump. Slot 2
crashed `HMIInternalApplication` (SIGSEGV, `evidence/m5-20261126-215353`,
`crash.HMIInternalAppl-11`); the safe base-metaobject scan is restored. The
current probe uses the item tree shape and the real `GroupLoader` getters.

### Next concrete actions

1. Inspect `w6-statusline-reparent-stock1` frames; if the stock QML is now
   visible, fix the **time group nil** (provider/QML component) and the
   `IInternalApp`/`ISettings` visibility/data inputs.
2. Decide the Apps/Nav RCT path (vendor data vs authorized synthetic row).
   The W1 broker hook should stay off for clean app-show tests.
3. Keep the stock lane at 0 failed units; re-run six-tile acceptance only after
   the status-line/Apps changes stop touching the HMI startup path.

