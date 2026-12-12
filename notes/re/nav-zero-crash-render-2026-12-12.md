# RE note — Navigation zero-crash run: why no frame, and the next render lever

**Date:** 2026-12-12 · **Lane:** offline log analysis (no QEMU run in this task) ·
**Branch:** `zeron/dec12-wave47-nav-render-re`
**Evidence:** `evidence/nav-mapupdate-2026-12-12-slot8/` (Slot 8, wave 47)
**Safety:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No firmware/QML/binary bytes changed.

## 1. What the run shows (verified facts)

`fbf51c62` recorded the first run where **both** shipped nav binaries survive:

- `NavigationApp` (pid 4265, `/usr/bin/ovip/Nav/NavigationApp`, stream port
  6257) and `NavKitApp` (pid 3980) both ran to the end of the witness window
  with **zero crashes**: nav-holder crash counters `0x38f8b2cc=0`,
  `0x3823a168=0`, `FDWATCH after=0x75414f18` (summary.json, `nav.log`,
  `navkit.log`).
- `NavigationApp` completed the whole client-side bring-up:
  `NAC_BRIDGE_CONNECT rc=0 10.0.2.2:6257`, 1920x720 pbuffer,
  `allocateBroker`/`sltStartSession`/`sltInitializationDone`/`sltAlive`/
  `sltApplicationIdAvailable`, `registerInputCommand(... INTER_HMI_OPEN_NAVIGATION ...)`
  and `INTER_HMI_OPEN_DEMOMODE` (nav.log, `CommandManagerImpl::registerInputCommand`),
  `onRegisterApplication`, `registerMe`, `RequestMapVisibilityStatus` (2x),
  `RequestRegionSelectionStatus` (1x), `GetMapUpdateRegionInfo` (2x),
  navcore `CreateSession` (Session + mapviewer), `GetMapData`,
  `GetPosition`/`GetAddress`, POI/weather/traffic/ASR registration.
- It produced **zero frames**: no `NAC_RT_GLDIAG swap#` line at all in
  `nav.log`; the summary counts `pixels=0`, `gl_swap=false`.
- It then shut down **cleanly**: `LocationInput SetAddress`/
  `DeleteLocationInput`, `Session DeleteSession` (both navcore and mapviewer),
  7x `ReleaseName`, `sltStopSession` + `deallocateBroker` (both broker
  sessions), `sltRemoveNotificationListItems`/`sltRemoveStatusLineGroups`/
  `sltRemoveNotificationPanelGroups`, `onUnregisterApplication`,
  `unregisterMe` (nav.log tail, DLT t=2746.9-2759.4 s).

## 2. What triggered the shutdown: the witness timeout kill, not a self-exit

The sequence in `console-app-timeout.log` is unambiguous:

```
SIX_PS_END_nav / SIX_WCHAN_END_nav
SIX_WATCH_TIMEOUT_nav          # 600 s app watch expired, no frame
...
chroot ... 'sh /tmp/nac/nac-tile-apps.sh kill nav ...; echo SIX_KILLED_nav'
NAC_TILE_LUC_SET_APP_MARKER created=1 path=/tmp/nac/luc-show-enabled
NAC_TILE_APP_KILLED tile=nav pid=4265
SIX_KILLED_nav
REGREPLY_MSG ... member=onUnregisterApplication sender=:1.216 dest=com.ovip.afw.ApplicationExecutionControl
```

`nac-tile-apps.sh kill` sends plain SIGTERM (`kill "$p"`); the shipped
NavigationApp TERM handler performs the full graceful ClientBroker/AEC
unregister seen in nav.log (`sltStopSession`, `deallocateBroker`,
`onUnregisterApplication`, `unregisterMe`). So:

- **Not** a NavigationApp self-exit decision (it sat in
  `poll_schedule_timeout`, state `S`, through the whole watch — SIX_PS/SIX_WCHAN).
- **Not** a failed D-Bus reply: every teardown call is a normal call, and the
  AEC `onUnregisterApplication` message is even captured on the bus watcher
  (`REGREPLY_MSG ... sender=:1.216`).
- The kill happened **after** the timeout; the clean unregister is the
  response to the SIGTERM. The `WindowManager::commit()` (`ZONE` context)
  line right before `sltStopSession` is normal teardown.

So the zero-crash milestone stands, and the "clean exit" is the harness kill
path, **not** a new NavKit-style premature termination. (`NavKitApp` still
deinitializes on its own shortly after FDWatcher init —
`Instrumentation DEBUG: Deinitializing instance: 0`,
`NAC_NAV_HOLDER DTOR ... kept=1`, manager back to null — unchanged from
`944cb8a1`; separate issue, not part of this note.)

## 3. Why NavigationApp never swapped: the tile tap was dropped by the bridge

NavigationApp's behavior is **correct stock behavior**: an app that has not
been shown does not render. The show never happened because the master never
opened it — and the master never opened it because the **tap never reached the
QML**. Chain (all in `app-logs/nac-combined-hmi.log`, the master process):

```
NAC_RT_NACI_RX type=0 x=568 y=360              # exactly whd_center('nav')
NAC_RT_TOPLIST data=0x25132a8 begin=0 end=1 want=0x1b5f140 found=0
NAC_RT_TOPLIST entry[0]=0x1b5ecd8              # only the 1920x720 background
NAC_RT_TOPLIST_LAYOUT A(index) d8=0 d12=1 array=0x25132b8 B(as pointers) d8=(nil) d12=0x1
NAC_RT_INJECT_STALE carousel window not found for injection ...; using focusWindow()
NAC_RT_INJECT_NO_WINDOW type=0
NAC_RT_INJECT_NO_WINDOW type=1
NAC_RT_INJECT_NO_WINDOW type=2                 # move+press+release all dropped
```

`NAC_RT_INJECT type=` count in that log: **0**. `QGuiApplication::focusWindow()`
returned NULL at tap time, and the address-only `topLevelWindows()` check
missed the carousel window `0x1b5f140` (the list held exactly one entry, the
background window `0x1b5ecd8`). With both guards failing,
`live_input_window()` in `nac_stream_bridge.c` returned NULL and
`deliver_input_events()` dropped the whole click burst. For comparison, older
runs (`evidence/r22/`, `evidence/w6-lucprobe1/`) show delivery succeeding
`via=focus` — the toplist miss is longstanding, the NULL focus is what changed
the outcome.

Consequences downstream (all consistent, none independently causal):

- Master never issues a nav `requestShow` (the captured clientbroker signals
  in `nac-dbus-watch.log` are only language/settings/status-line +
  `sgnShowInternalPanel i0` — nothing for Navigation).
- The registered stock input command path
  (`CommandManagerImpl::registerInputCommand ... INTER_HMI_OPEN_NAVIGATION`)
  never fires — it needs the delivered tap.
- `NavigationApp` stays hidden → no QML render → no `eglSwapBuffers` → no
  frame on port 6257 → witness counts `pixels=0` → timeout → kill (§2).

## 4. Secondary defect found: the launcher's "shown" check false-positives

`show_master_or_reclick()` (`emulator-rt/guest/nac-tile-apps.sh`) waits after
each `sltLUCEnable` + `sltMainScreenActive` re-arm for:

```
grep -aqE 'NAC_RT_GLDIAG swap#|NAC_RT_STREAM_CONNECTED' "$work/$1.log"
```

The bridge prints `NAC_RT_STREAM_CONNECTED` at **egl init, before any swap**,
so this fired at `after=0s` for every app:

```
NAC_TILE_APP_SHOWN tile=nav attempt=1 after=0s
NAC_TILE_APP_SHOW_SENT tile=nav
```

`nav.log` contains `NAC_RT_STREAM_CONNECTED=10.0.2.2:6257` and **no**
`NAC_RT_GLDIAG swap#` — the app never swapped. The OR-pattern turned
"connected" into "shown", stopped the bounded re-arm loop after attempt 1, and
hid the real state. `six_tile_witness.py` already keeps the two apart
(`rec['connected']` vs `rec['gl_swap']`); only the launcher conflated them.

## 5. Fixes implemented (emulator-side only, no guest byte touched)

1. **Bridge — `emulator-rt/guest-src/nac_stream_bridge.c`
   `live_input_window()`:** on the GUI thread (`gui_thread=1`, i.e. inside
   `eglSwapBuffers` / the `sendPostedEvents` tick), after the
   `topLevelWindows()` check and a NULL `focusWindow()` both fail, fall back
   to `hmi_last_rendered` — the window `QQuickWindow::afterRendering`
   (nac_hmi_trace.h) set and the render loop is presenting at that very
   moment, so the pointer is alive by construction (the stale-pointer risk the
   topLevelWindows guard exists for does not apply to it). New marker
   `NAC_RT_INJECT_LASTRENDERED win=... carousel=...`; on the socket thread
   (`gui_thread=0`) behaviour is unchanged. This restores delivery of the
   stock tile tap into the real carousel QML → stock CommandManager →
   `INTER_HMI_OPEN_NAVIGATION` → master opens NavigationApp through the
   shipped path. No pixels are drawn by the host (G8 respected).
2. **Launcher — `emulator-rt/guest/nac-tile-apps.sh`
   `show_master_or_reclick()`:** "shown" now means the app's own first swap
   marker only (`NAC_RT_GLDIAG swap#`); `NAC_RT_STREAM_CONNECTED` no longer
   counts, so the bounded LUC re-arm loop actually keeps trying while an app
   is connected-but-hidden instead of declaring `NAC_TILE_APP_SHOWN after=0s`.

Both changes verified offline (no QEMU):

- `tests/test_inject_lastrendered_fallback.py` (new): fallback ordering
  (toplist → focus → last-rendered), GUI-thread-only gate, no dereference of
  the fallback pointer, single call site carries the flag, plus
  `cc -fsyntax-only` on all four bridge build variants.
- `tests/test_tile_apps_luc_gate.py`: new regression
  `test_stream_connect_without_a_swap_is_not_shown` pins nav.log's exact shape
  (`STREAM_CONNECTED`, no swap → NOT shown, re-arm continues, bounded
  exhaustion). All existing re-arm tests still pass.
- Also green: `test_hit_probe` (incl. bridge syntax across variants),
  `test_input_fault`, `test_input_coords`, `test_viewer_input_wire`,
  `test_bridge_connect`, `test_home_witness_wiring`.

Pre-existing, unrelated failures in this shared worktree (unrelated files, not
touched here): `test_master_gate_probe` (missing `capstone` module on this
host), `test_climate_entry_budget`, `test_nav_strace_prep`
(`nac-tile-diag-env.sh` export list), `test_g2_combined`,
`test_nav_profile_provider`, `test_pcl_fixture_spec`,
`test_phone_forwarding_chain`, `test_screen_tour_coverage`,
`test_statusline_datetimedisp`, `test_instant_boot`, `test_instant_liveness` —
other lanes' in-flight work.

## 6. What to run next (gated)

Repack the bridge `.so` and run the nav tile through the gate:

```
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Expected markers if the lever is right: `NAC_RT_INJECT_LASTRENDERED`
(or `via=focus` as in the older passing runs) instead of
`NAC_RT_INJECT_NO_WINDOW`, then a master `requestShow` for the nav screen,
then `NAC_RT_GLDIAG swap#0` in `nav.log` — Navigation's first swap →
`open=true` → then the counted `0x20` HOME witness for `show_delta=1`. If the
tap now delivers but Navigation still does not swap, the next discriminator is
the master's post-open route (whether `sltMainScreenActive` must land after
the app's `sltApplicationIdAvailable`, which the re-arm loop now genuinely
retries), not the input path.

## 7. Addresses / artifacts

- Dropped tap: `nac_stream_bridge.c` `deliver_input_events()` /
  `live_input_window()` (pre-fix); fallback now the third branch of
  `live_input_window()`.
- Killer: `nac-tile-apps.sh` `kill)` branch → `NAC_TILE_APP_KILLED tile=nav pid=4265`.
- Graceful unregister: nav.log tail, DLT t=2746.9-2759.4 s (pid 4265).
- Tap coordinates: `tools/nac_tile_router.py` `whd_center('nav') = (568, 360)`.
- NavKit premature deinit (unchanged, separate): `navkit.log`
  `Instrumentation DEBUG: Deinitializing instance: 0`,
  `NAC_NAV_HOLDER DTOR self=0x76fb7840 kept=1`.
