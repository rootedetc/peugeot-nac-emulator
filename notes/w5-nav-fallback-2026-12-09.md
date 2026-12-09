# w5 nav fallback (L6 §7) — the rc=139 named

**Date:** 2026-12-09 · **Lane:** wave-5c L6 fallback · **Worktree**
`/private/tmp/nac-w5/nav-fb` · **Branch** `zeron/w5-nav-fallback` (from
`origin/main` `f25db9b1`) · **Slot 6** · **Image
sha256** `rt.cpio.gz c4f901ba744c0e1fba03c578687a0e0280a32edfc5e82a14003c5fdbb2cb8dd8`
(`rt-stock.cpio.gz ba5526fe…`).

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Everything below is what the run consoles say;
no QEMU or slot lock was left behind (checked after the last run).

**Card:** `notes/wave5-content-lanes-2026-12-09.md` L6 §1 + its §7 fallback
("`NAC_RT_NAV_HOLDER_TRACE=0` + `NAC_RT_DBUS_WATCH=1 NAC_RT_DLT=1`, stock lane,
no preload"). Post-B8 switch applied: `NAC_PROFILE_DET=1` + the SSW chain
(`NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1
NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0`).

Exact commands, image pins and the preload statement:
`evidence/wave5-nav-fallback-2026-12-09/command.txt`.

---

## 0. TL;DR

**Yes — the fallback named the death, for both processes, in run 6c.** The two
runs that followed the card literally (6, 6b) never launched the nav HMI app:
with `NAC_RT_DLT=1` the pre-land save gate becomes strict and the HMI master's
`CKey::save` never returns TRUE in this lane, so `NAC_TILE_APP_LAUNCH_SKIPPED`.
The labelled third run (same §7 env, only `NAC_RT_TILE_LUC_SET_APP=0`, which
gates the app *show*, not the launch) reached the app and produced:

* `NavigationApp` (the tile app whose exit is the `rc=139`):
  `NAC_RT_CRASH sig=11 comm=NavigationApp … pc=38c2986c …
  pc_sym=_ZN20CMapUpdateController26requestMapVisibilityStatusEv+0xc8 in
  /usr/lib/ovip/Nav/libNavigationAppLogicLib.so.1`, with
  `NAC_RT_CRASH_LR sym=_ZN6QDebugD1Ev+0x64 in /usr/lib/libQt5Core.so.5`.
* `NavKitApp` (the engine): `NAC_RT_CRASH sig=11 comm=NavKitApp … pc=38f8b2cc …
  pc in /usr/lib/navkit/libNavKit.NDS.so (base 0x37970000)`, and the shipped
  handler's `CRASH DETECTED with signal 11` backtrace is 40/40 frames
  `libNavKit.NDS.so() [0x38f8b2cc]` (`SIX_NAV_CRASH_38F8B2CC=38`,
  `SIX_NAV_CRASH_3823A168=0`).

**Both crashes happen with no holder-bind shim in `LD_PRELOAD`.** The
`0x38f8b2cc` fault is therefore stock behaviour, not an artefact of the holder
fixture. P-HAND as worded in
`notes/re/nav-prebus-death-2026-12-07.md` §6 (hang inside the shipped handler
under the shadow-fixture mutex) is **not supported by this run**: the fault is a
SIGSEGV at the known consumer PC, reproduced without the fixture.

---

## 1. Run 6 (as specified) and 6b (labelled retry) — no-claim, app never launched

Both runs: `NAC_MASTER_WAIT owned=1 wait=12s attempt=1` (master guard not
stalled), nav engine stack up, then the pre-land gate:

```
NAC_TILE_SLT_MSA tile=nav unit=navapp.service tag=pre1 reply=ok      (x20)
NAC_TILE_PRELAND_SAVE attempt=20 before=0 after=0
NAC_TILE_LUC_SET_APP tile=nav unit=navapp.service attempts=20 ok=20 saved=0
NAC_TILE_PRELAND_SAVE_UNCONFIRMED tile=nav unit=navapp.service attempts=20 reason=no_save_true
NAC_TILE_LUC_ARM tile=nav unit=navapp.service state=unconfirmed
NAC_TILE_APP_LAUNCH_SKIPPED tile=nav reason=preland_save_unconfirmed
NAC_TILE_START_RC tile=nav rc=4
```

Why this is a harness interaction and not a nav verdict: the gate counts
`CKey::save(QString: navapp.service ): TRUE` in `/tmp/nac-dlt-receive.log`
(`emulator-rt/guest/nac-tile-apps.sh` `luc_context_arm`). With `NAC_RT_DLT=0`
(the earlier L6 runs) the file does not exist, the gate takes
`NAC_TILE_PRELAND_SAVE no_dlt … fallback=reply_ok` and arms on the 20/20 broker
replies. With `NAC_RT_DLT=1` the file exists, but the DLT carries only the boot
saves, all FALSE (`CKey::save(qint8: 0/FALSE, quint8: 0/FALSE, QString: en-EN/FALSE`),
and no save attempt for `navapp.service` at all. Run 6's DLT capture itself was
healthy: `NAC_RT_DLT_OK tcp_alive=1 offline_files=0 bytes=446464`. Run 6b added
`NAC_RT_APP_SERVICES=1` (`NAC_RT_PERSIST_START persadm` / `perscache`): same
outcome, `saved=0`, `attempts=20` (one earlier sequence stopped at 19).

Both are committed as no-claims:
`console-6-specified-end.log` + `summary-6-specified.json`,
`console-6b-retry-appservices-end.log` + `summary-6b-retry-appservices.json`
(both `"tag": "preland-save-unconfirmed"`, `"pass": false`).

---

## 2. Run 6c (labelled discriminating run) — the death named

Only deviation from run 6: `NAC_RT_TILE_LUC_SET_APP=0` (the launcher default).
The LUC set-app context is what `mRequestedAppId` needs for the master to *show*
the app; the app process is launched regardless, and the death is what this run
was for. `NAC_TILE_LUC_SET_APP_SKIPPED tile=nav reason=opt_in_off` is the
marker. Everything else is run 6's env (DLT + DBus watch on, no holder preload).

### 2.1 Launch / exit facts

```
NAC_TILE_NAV_STACK launch=NavKitApp reflect=uds:///run/navkit;3000
NAC_TILE_NAV_STACK launch=GenKit
NAC_TILE_NAV_STACK ready=MapMatchedPosition
NAC_TILE_APP_LAUNCH tile=nav pid=3802 port=6057 bin=/usr/bin/ovip/Nav/NavigationApp
NAC_TILE_APP_EXIT tile=nav rc=139 secs=120
NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation
… retry …
NAC_TILE_APP_LAUNCH tile=nav pid=5207 port=6057 bin=/usr/bin/ovip/Nav/NavigationApp
NAC_TILE_APP_EXIT tile=nav rc=139 secs=62
NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation
```

Two launches, two `rc=139` exits (120 s / 62 s) — the tile retry, not two boots.
`SIX RUN SUMMARY … app_launch=True … stream_connected=True … pixels=0 …
open=False home=False`; the nav stream connected (`NAC_RT_STREAM_CONNECTED=10.0.2.2:6057`)
but no app frame ever swapped.

### 2.2 The named crashes (verbatim)

```
NAC_RT_CRASH sig=11 comm=NavigationApp pid=? ppid=5207 tid=5210 pc=38c2986c lr=35db2ca0 sp=7ec86040 fp=350a48f8 fault=00000000 pc_sym=_ZN20CMapUpdateController26requestMapVisibilityStatusEv+0xc8 in /usr/lib/ovip/Nav/libNavigationAppLogicLib.so.1
NAC_RT_CRASH_LR sym=_ZN6QDebugD1Ev+0x64 in /usr/lib/libQt5Core.so.5
```

```
CRASH DETECTED with signal 11
Backtrace corrupt (40 frames reported). Truncating to 40 frames
  bt#0 NavKitApp() [0x6cfe0]
  bt#1 libc.so.6(__default_sa_restorer_v2+0) [0x34f9fdb0]
  bt#2 libNavKit.NDS.so() [0x38f8b2cc]
  … bt#3 … bt#39: libNavKit.NDS.so() [0x38f8b2cc]
NAC_RT_CRASH sig=11 comm=NavKitApp pid=? ppid=1 tid=5181 pc=38f8b2cc lr=3a474410 sp=75f11b20 fp=3a474454 fault=00000000 pc in /usr/lib/navkit/libNavKit.NDS.so (base 0x37970000)
```

Each record appears several times in the console because the evidence dump
prints it repeatedly; it is one event per process, not repeated crashes.

### 2.3 Preload/holder state (why this is a stock fault)

```
SIX_NAV_HOLDER
ls: /tmp/nav-holder.log: No such file or directory
SIX_NAV_HOLDER_END
SIX_NAV_WD
NO_WD_LINE
ls: /tmp/nav-wd.log: No such file or directory
SIX_NAV_WD_END
SIX_NAV_CRASH_38F8B2CC=38
SIX_NAV_CRASH_3823A168=0
```

No `NAC_NAV_HOLDER` markers, no `NAC_TILE_NAV_HOLDER_BIND`, no `NAC_NAV_WD`
markers, no `TRACE pers=` line: the shim was absent and the trace off, as the
fallback requires. `libNacCrash.so` was the only preload
(`NAC_TILE_NAV_CRASH bind=preload path=/tmp/nac/libNacCrash.so`).

### 2.3 MapMatchedPosition readiness

`NAC_TILE_NAV_STACK ready=MapMatchedPosition`, the navcore mock owned the name
(`NAC_NAVCORE_NAME_OWNED name=org.genivi.navigationcore.MapMatchedPosition rc=1`)
and answered `GetPosition`/`GetAddress` (`NAC_NAVCORE_CALL … sender=:1.185 /
:1.252`). The app's own `NAC_DBUS_CALL … MapMatchedPosition method=GetPosition /
GetAddress` lines are the last calls before the NavigationApp crash record.

### 2.4 DLT and D-Bus watch around the death

* The guest DLT capture is **not exported** by the witness. The console's final
  DLT tail shows `GenKit::CClientReflectionConnectionListener::UpdateConnectionState():
  Timeout on reflection connection: NAVKIT` and `… NAVKIT_FTS` repeating after
  NavKitApp died (its IPC endpoints gone); excerpt in
  `dlt-nav-excerpt-6c.log`.
* `NAC_RT_DBUS_WATCH=1` was armed (`NAC_RT_SERVICE_HOOK 93-dbus-watch.sh`), but
  the witness's in-console watch dumps are empty (`SIX_WATCH_CB_END`,
  `SIX_WATCH_CB_TAIL_END`) and it does not export `/tmp/nac-dbus-watch.log` for
  the nav tile. The D-Bus evidence we do have is the app's own
  `NAC_DBUS_CALL` stream (above), not the passive watcher.
* `NAC_PROFILE_MOCK_EDGES control=0 nop=… register=… notify1=… notify2=…
  target=…`: the DET stub was the active one; `NAC_HOME_SSW` was exported
  (`NAC_DIAG_EXPORT_OK_NAC_HOME_SSW=1,0x24,5`) but no SSW shim readback or
  `filter_ret` line exists because HOME was never reached.

### 2.5 HOME verdict fields

Nav is `separate:nav` and was never judged for HOME:
`SIX_HOME_WITNESS_SUMMARY … "separate": ["nav"], "witness_dispatches_total": 0`,
`home_verdicts: {"nav": null}`. There is therefore **no** windowed
`inject_count` / `window_home_inputs` / counted-requestShow field to report for
this lane (those exist only in a HOME verdict). This is the expected shape, not
a HOME failure claim.

---

## 3. Verdict

| Question | Answer |
|---|---|
| Did the fallback name the death PC/function? | **Yes** (run 6c): NavigationApp `pc=38c2986c` `_ZN20CMapUpdateController26requestMapVisibilityStatusEv+0xc8` in `libNavigationAppLogicLib.so.1`; NavKitApp `pc=38f8b2cc` in `libNavKit.NDS.so`. |
| Is the death dependent on the holder shim? | **No** — no holder preload was present and `0x38f8b2cc` still faulted (`SIX_NAV_CRASH_38F8B2CC=38`). |
| Is P-HAND (hang under the fixture mutex) supported? | **Not by this run**; the observed mode is SIGSEGV at the stock consumer PC. (The §7 run has no watchdog by design, so a hang elsewhere cannot be excluded from this evidence alone.) |
| Is nav open? | **No** — `pixels=0`, `open=False`, `home=False`; the app never swapped a frame. |

**Pins for the next RE package:** `libNavigationAppLogicLib.so.1` sha256
`656c54691cf840ab43aa67b01378dd50108bc83565bac09a068d4d6c5c1f31fb`;
`libNavKit.NDS.so` sha256 `ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e`
(the 0x38f8b2cc fault site already analysed in `notes/nav-holder-run-2026-12-07.md` §11.3).

---

## 4. No-claim discriminators (what is still not established)

1. **The pre-land gate with DLT on.** The §7 recipe as written cannot launch
   the nav HMI app in this lane. Next discriminator: make the gate's escape
   usable with DLT on (forward `NAC_TILE_PRELAND_REQUIRE=0`, or teach
   `luc_context_arm` that a `reply=ok` arm is acceptable when the master is
   owned and the DLT has no save line), with tests; or run the fallback with
   DLT off and accept losing the DLT half.
2. **The exact faulting instruction.** The crash handler names
   `requestMapVisibilityStatus+0xc8` and the LR (`QDebug` dtor) but the
   library's runtime base is not printed, so `0x38c2986c` is not yet mapped to a
   file offset. Next: resolve the load base (maps from the app process) and
   disassemble around `+0xc8`.
3. **Causality between the two crashes.** NavKitApp dies at `0x38f8b2cc` and
   NavigationApp at `requestMapVisibilityStatus+0xc8`; whether the second is a
   consequence of the first (engine IPC gone) is open.
4. **The D-Bus watch log.** Not exported for nav; a witness plumbing fix (same
   class as B13) is needed before the passive watcher can be read.
5. **Witness exception B14.** This run ends `tag=exception` on
   `KeyError('hw_token')` in the no-frame path (known bug, fix branch
   `zeron/w5-hwtoken-fix`); the crash records above were captured before it and
   are unaffected, but the run is not a witness pass.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
