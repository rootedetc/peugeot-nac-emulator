# Post-FDWatch: NavKitApp is clean; the gate is now NavigationApp's own crash

Date: 2026-12-12 · Lane: slot 8 evidence `evidence/nav-astra-fdwatch-2026-12-12-slot8/`
(`/tmp/nav-astra-fdwatch/`), run under `NAC_RT_NAV_HOLDER_TRACE=fdwatch`
(console + full app logs in `app-logs/`, `summary.json`).

**TL;DR.** The holder-fixture lane works: `NavKitApp` no longer crashes at
`0x38f8b2cc` (and never reaches the `0x3823a168` gate) — both counters are 0 and
the process deinitializes cleanly. The remaining death is **NavigationApp**, at
the same PC wave 5 already saw (`CMapUpdateController::requestMapVisibilityStatus+0xc8`,
`fault=0`). Next lever: resolve that library's load base from the crash handler
(maps are not printed today) and disassemble around `+0xc8` to name the null
deref.

## 1. NavKitApp: no crash — counters 37/38 -> 0

- `navkit.log` (full run): holder bind succeeded (`BIND via=shipped_setter … ok=1`,
  `FIXTURE … slot08_store=1`), then `SLOT8 self=0x76edd840 r1=0x75414ee4`,
  `FDWATCH init slot=0x3ab6997c`, `FDWATCH after=0x75414f18`,
  `OBSERVER_PROBE obs=0x75414ee4 unread=1`, `DTOR self=0x76edd840 kept=1` —
  the fixture and the FDWatch observer both registered without a fault.
- Crash counters: `SIX_NAV_CRASH_38F8B2CC=0`, `SIX_NAV_CRASH_3823A168=0`
  (`summary.json` `nav_holder.crash_counts`), i.e. **neither** the known
  `0x38f8b2cc` consumer crash **nor** the `0x3823a168` gate fired. No
  `NAC_RT_CRASH` record exists for `NavKitApp` anywhere in the console.
- NavKitApp reached a clean exit path: the run banner completes and
  `Instrumentation DEBUG: Deinitializing instance: 0` / `Deinitialization of
  instance: 0 done.` is printed (`navkit.log` tail). So: not a crash, and not a
  silent hang — the process deinitialized.

## 2. NavigationApp: same PC as wave 5, `fault=0`

- Console (`console-app-timeout-end.log:995` and `:1126`):
  `NAC_RT_CRASH sig=11 comm=NavigationApp pid=? ppid=5812 tid=5817
  pc=38c2986c lr=35db2ca0 sp=7eec3040 fp=350a48f8 fault=00000000
  pc_sym=_ZN20CMapUpdateController26requestMapVisibilityStatusEv+0xc8
  in /usr/lib/ovip/Nav/libNavigationAppLogicLib.so.1`
  (the record appears twice with identical content, same `sp`/`fp` — one crash
  site recorded twice, not two distinct sites).
- `NAC_RT_CRASH_LR sym=_ZN6QDebugD1Ev+0x64 in /usr/lib/libQt5Core.so.5` — the
  LR lands in the QDebug destructor, consistent with the crash firing inside a
  logging/format path in `requestMapVisibilityStatus`, not inside NavKit code.
- Context around the death (`app-logs/nav.log`): the app completes
  `org.genivi.mapviewer.Session CreateSession` and `MapMatchedPosition`
  calls, i.e. startup reached the map-viewer stage, then died before bus
  ownership ("app died before bus ownership"; both tile launches ended in
  `NAC_TILE_APP_DIED`). `pixels=0` and `stream_connected=False` follow from the
  death, not from a separate fault.

## 3. What this settles

- The `0x38f8b2cc` blocker is **cleared by the fixture**, not avoided by
  accident: `NavKitApp` survives a full boot with the holder bound and never
  hits the crash site (was 37/38 crash records per run before).
- The `requestMapVisibilityStatus` death is **independent of NavKitApp's
  state**: with NavKitApp up and crash-free, NavigationApp still dies at the
  identical PC. This falsifies "NavKitApp not running is why NavigationApp
  dies" as the sole explanation for this crash.
- The first-frame blocker is now exactly **one site**:
  `CMapUpdateController::requestMapVisibilityStatus+0xc8`
  (`libNavigationAppLogicLib.so.1`, base not yet resolved).

## 4. Concrete next lever

1. Capture `/proc/<pid>/maps` (or the load base) for `NavigationApp` in the
   crash handler / wrapper, so `pc=0x38c2986c` can be mapped to a file offset —
   same standing rule as `nav-holder-run-2026-12-07.md` §7. The handler already
   prints the LR symbol; the base line is the missing piece.
2. Disassemble around `requestMapVisibilityStatus+0xc8` in
   `libNavigationAppLogicLib.so.1` (sha256 `656c5469…`, run 5wd reference) to
   name the dereferenced object. `fault=0` + the `QDebug` dtor in LR points at
   a log/format call on a null member; candidates are the map-viewer session
   state the function reports (`CreateSession` had just run) — but the
   instruction, not a guess, decides which dependency must be present before
   the call.
3. Then either satisfy that dependency emulator-side (fixture/mock, no shipped
   byte edits) or, if the dependency is a missing HMI-side counterpart, gate
   NavigationApp's visibility-status path accordingly.

Not levers (unchanged from `nav-location-store-2026-12-11.md` §6): shipped-byte
edits; PCL seeding alone; owner-map staging (already staged here — the crash
still fired).

## Observations vs inferences

- Observed: all markers/PCs/counters quoted above from
  `evidence/nav-astra-fdwatch-2026-12-12-slot8/` and `/tmp/nav-astra-fdwatch/`
  (`navkit.log`, `nav.log`, console).
- Inferred: that the clean-deinit in `navkit.log` is a graceful exit (no crash
  record corroborates it); that the twice-printed crash record is one crash.
- Unknown: whether `requestMapVisibilityStatus+0xc8` fires with the same
  arguments regardless of map content — needs the base-resolved disassembly
  first.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
