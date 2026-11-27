> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# END-TO-END STATUS — 2026-11-24 (post-orchestration)

Scope: the real nac Wave 4 firmware under QEMU. This is the honest matrix after
the W1–W6 workstreams and the stock-systemd lane work. `vehicle_tested=false`,
`installable=false`, `installability_verified=false`.

## Cloud session 2026-11-26 (this sandbox, Debian 13, 5 host cores)

- Sandbox rebuilt from scratch: `boot-assets` release bundle + Zig 0.14.1 from
  the release, QEMU 10.0.13 installed into `~/.local/qemu` from Debian trixie
  .debs (no sudo); `check_assets.py --staged` OK, `check_host.sh` PASS.
- **SMP lesson (sandbox-specific):** with the default `NAC_RT_SMP=1` the full
  luc/statusbar lane wedges under guest load ~12 (`evidence/w6-apps-shim3-kill2..kill5`):
 even `NameHasOwner org.freedesktop.DBus` times out, master never comes up.
 Per-run `NAC_RT_SMP=4` (a documented win on slow TCG hosts; the Mac default
  stays SMP=1 per `evidence/boot-bench`) makes the same lane healthy:
  carousel ready, app launched, clean witness end (`evidence/w6-apps-shim3`).
- systemd1 shim v2 (`evidence/w6-apps-shim3`): fixed a wedge bug — an exact
  handler *and* a fallback on the same object path made libdbus reject the
  registration and the old code then left the owned name un-dispatched (kills
  every systemd1 caller). Now: fallback on the parent path; JobRemoved +
  PropertiesChanged emission, unit object paths with Properties answers.
  Verified in-boot: shim owns `org.freedesktop.systemd1`, answers
  `Manager.GetAll` + `Subscribe`; names at probe time include
  `org.ovip.uifwk`, `org.ovip.uifwk.hmilc`, `org.genivi.NodeStartupController1`,
  `org.genivi.NodeStateManager`.
- Apps tile (honest FAIL, same functional gap as the Mac): InternetApplication
  launches (`SIX apps queued/launched`) but registers 0 `shm.screens.uifwk.ovip`
  slots — no `sgnShowMainScreen` because NSC never reaches `StartUnit luc@...`.
  NSC stops after `Manager.Subscribe` + manager `Properties.GetAll`.
  Next: extended probe (`98-luc-probe.sh`) dumps `Consumer.GetNodeState`,
  `GetApplicationMode`, NSM root + `NodeStartupController1` API to identify
  the missing NSC state-machine step.

## What now works

| Area | State | Evidence |
|---|---|---|
| Real combined HMI lane | Carousel + sidebars + real Media/Phone apps | `evidence/baseline-media`, `evidence/final-phone` |
| Stock-systemd entire-OS lane | Real `/sbin/init`, systemd multi-user, **0 failed units** in the no-display PASS; real HMI frame in `--with-display` | `evidence/m5-20261124-214519`, `evidence/m5-20261124-225331` |
| Stock HMI frame | Genuine 1920×720 carousel rendered by shipped HMIInternalApplication; NACF stream on 5555 | `evidence/m5-20261124-225331/frame-1920x720-nonblack-seq0.png` |
| Media tile | Real Media UI, 10,712 px, sidebar HOME | `evidence/r25`, `evidence/verify-media-hooks` |
| Phone tile | Real Bluetooth-search/no-phone UI, 11,904 px, HOME | `evidence/r32`, `evidence/final-phone` |
| Settings tile | Real Settings primary panel (“Audio settings”, profiles), 33,786 px, SettingsHMI owner, HOME | `evidence/guard-settings` |
| Drive tile | Real Drive panel (Flow/Statistics/Charge), 22,428 px, DriveService owner, HOME | `evidence/guard-drive` |
| Stock sidebars/status art | Real LW/RW Pixel_hd sidebars + carousel, 466,755 px, 0 failed units | `evidence/m5-20261124-233616`, `evidence/m5-20261125-004600` |
| Status-line group registry | `NAC_STATUSLINE_SHM` group 0/1 records written with the stock Time/Temperature QRC paths | `evidence/m5-20261125-004600` |
| Radio | Real RadioApp frame (Band/Options/Frequency/Presets/SOURCES), 20,978 px; mock tuner answers the real RadioMessageService protocol | `evidence/m3-radio-audio` |
| FOM popup | Native `FORGE_0007SkinLogic.qml` popup visibly injected over the carousel | `evidence/r28` |
| Mock vehicle/CarInfo | Real sensor names/peer bus; CarInfo clock + outside temperature data; master registers all sensor ids | `evidence/m2-vehicle` |
| Master show helper | Reads `shm.screens.uifwk.ovip` and calls `ScreenManagerServer.requestShow(int32)` | `notes/W4-NAV-INTERNET.md` |

## What is still blocked

| Area | Blocker |
|---|---|
| Settings/Drive SIGSEGV | **FIXED**: `libNacStrlenGuard.so` interposes `strlen`, which the stock OVIP logger called with address `0x1` (`pc=libc+0x79e00`, `lr=libOvipLogger+0x2dd4`). Both apps now render. |
| Status line text | CarInfo clock data is live, sidebars/art render, and group 0/1 SHM records are written, but the time/temperature QML still does not paint; HmiAfwk remote objects remain absent (`internal=0 settings=0 com=0`). W5's latest PASS is `evidence/m5-20261125-004946`. |
| Master HmiAfwk | QSF DB says these are remote `org.ovip.uifwk` objects. The corrected appId is `V:s:HMIInternalApplication` (variant containing `(s)`), but even that sequence does not create `/com/ovip/afw/HmiAfwk/*`. The profile mock can make the master own `org.ovip.uifwk`, yet the adaptors are still missing. |

| Navigation / Internet | App bus can start, but no app frame yet; `requestShow` helper not proven in a stable-carousel boot. Nav also needs map data (stock `PSA.NKS` absent). |
| Radio/Audio data | Radio screen renders; station/frequency/RDS parsing is incomplete. AudioApp frame not captured; AudioSystemAdapter/SoundGenerator names not owned. |
| Stock display stack | `DisplayConfigurationService`/`DisplayManager` do not own their bus names; `SurfaceManager` SIGSEGVs; HMI Type=notify READY not observed (process/frame live). Sidebars/status bar absent in stock-systemd frame. |
| CarPlay | Still requires an iPhone + car/bench for wired/wireless proof; service state only. |

## Immediate next steps (ordered)

1. **HmiAfwk/status line:** use `V:s:HMIInternalApplication` on the real stock master, verify `/com/ovip/afw/HmiAfwk/*`, and get a PNG with clock/temperature text. This is the current W5 task.
2. **Nav/Internet:** rerun the W4 `requestShow` test on the stable carousel; stage a mock `PSA.NKS`/GPS for nav. Current W4 task.
3. **Stock display:** sidebars/art now render; only clock/temp text and HMI Type=notify readiness remain.
4. **Radio data:** finish the tunerTuneInformation/deserializeListMessages field layout and the `0xd1 0x04` poll guest script.
5. **Acceptance:** run all six tiles on the stable defaults (Media/Phone/Settings/Drive PASS, Apps/Nav pending), then the stock lane. Only mark a tile PASS with a saved PNG + markers.

## Repro

```sh
# diagnostic lane, one target at a time
SIX_TILES=media python3 tools/six_tile_witness.py
SIX_TILES=phone python3 tools/six_tile_witness.py

# native UI proof
python3 tools/fom_popup_witness.py

# stock-systemd entire-OS lane
python3 tools/stock_full_boot.py --timeout 1200
python3 tools/stock_full_boot.py --with-display --timeout 1800

# all six tiles / acceptance
./run-full.sh --tiles media,phone
```

QEMU is always snapshot/read-only; no NAND/SWL writes. `vehicle_tested=false`,
`installable=false`.

---

## 2026-11-26 verified matrix (owner Mac, strict witnesses; supersedes older rows)

`vehicle_tested=false`, `installable=false`. All rows are real gated QEMU boots
on the owner's Mac with the strict witness (a rejected NACI push does not count
as HOME). Nothing here is an on-car or flashable claim.

| Area | State | Evidence |
|---|---|---|
| Media tile | **PASS** strict, 10,712 px, stream + HOME | `evidence/w6-six-tile-1` |
| Phone tile | **PASS** strict, 11,904 px, stream + HOME | `evidence/w6-six-tile-1` |
| Settings tile | **PASS** strict, 33,786 px, stream + HOME | `evidence/w6-six-tile-1`, `evidence/w6-diag-groups3` |
| Drive tile | **PASS** strict, 22,428 px, stream + HOME (cloud sandbox never achieved this) | `evidence/w6-six-tile-1` |
| Internet/Apps tile | **FAIL** — InternetApplication registers ClientBroker + AEC, then stalls before `registerScreen`; `shm.screens` slots=0 | `evidence/w6-six-tile-1`, `evidence/w6-apps-luc*`, `evidence/w6-apps-shim*` |
| Navigation tile | **FAIL** — NavigationApp aborts before bus ownership | `evidence/w6-six-tile-1` |
| Stock systemd lane | **PASS** — `REPORT_DONE`, `FAILED_COUNT n=0`, stream + real frames, both WHD sidebars attach | `evidence/w6-stock-stable2`, `evidence/w6-stock-probe1` |
| Status-line clock/temp text | **BLOCKED** — SHM records write, real `StatusLineApi` visibility slot executes, but the status-bar QQuickWindows share one minimalegl EGL surface and never paint into the NACF frame | `evidence/w6-stock-probe1/3`, `evidence/w6-grab3` |
| Boot speed | default `NAC_RT_SMP=1` is faster on the Mac: carousel 60.4 s vs 79.2 s at SMP=4 | `evidence/boot-bench/mac-smp1*`, `mac-smp4*` |

Corrections to older rows:
- `shared.hmicommon.syshmi.ovip` **exists**; the earlier `state=absent` was a
  wrong Qt keyfile in `libNacStatuslineShm.so`. Correct keyfile:
  `/tmp/qipc_sharedmemory_sharedhmicommonsyshmiovip7c15d0dc6a4931bcbf4b1f7fa15bd4799f61772c`.
- `grabWindow()`, Xvfb `XGetImage()`, `NAC_RT_NSM_DRIVE=1` and public NSM state
  setters are all proven dead ends for this lane; see
  `notes/CLOUD-HANDOFF-2026-11-26.md` §Dead ends.
- Root cause for Apps/Nav: the real `systemd --user` segfaults on this kernel,
  so the stock Node Startup Controller never starts its `luc@` units and never
  drives NSM to LUC registration -> no `sgnShowMainScreen` -> apps never
  register a screen. A minimal `org.freedesktop.systemd1` shim exists on main
  and is the current work item (`notes/CLOUD-HANDOFF-2026-11-26.md` Task A).

### Cycle 2 (2026-11-26 evening) — `evidence/w6-luc-target-1`

- systemd1 shim v3 tried to synthesise the real-systemd target startup
  (`focussed.target`/`unfocussed.target`/`lazy.target` `JobRemoved`) from a
  worker thread; it emitted one event then the shim process died (name
  unowned, `Spawn.ChildExited`). NSM stayed `(2,1)`, NSC never created the
  target unit proxy, apps still FAIL/0 px. Reworked as v3b: schedule from the
  dispatch loop (no second thread), 9 spaced events, 30 s keepalive.
- **Freeze-cause correction:** the cloud-session "NSC spawn freeze" was a
  dropped line-continuation backslash in `hmi-start.sh` (commit `6d086fd`)
  that ran NSC synchronously in the boot script; fixed here.

---

## 2026-11-26 late-evening update (root agent, owner Mac)

Apps/Nav status is now precise, not "waiting for the shim":

- **Working:** systemd1 shim v2/v3 (real Manager contract + unit properties +
  JobRemoved/PropertiesChanged + escaped unit object paths), synthesized
  `focussed/unfocussed/lazy.target` startup, NSC `target_startup_monitor`
  driving NSM node state 2->3->4->5 (FullyOperational), and the full stock LUC
  registration chain: NSC Begin/Register/Finish LUCRegistration ->
  `last-user-conext` persisted + replayed -> `StartUnit luc@...` ->
  `luc-client.sh`. Evidence: `evidence/w6-luc-target-3`,
  `evidence/w6-luc-seed-1`, `evidence/w6-luc-session-2`.
- **Blocked by missing factory data:** the master's app show
  (`ClientBroker::sgnShowMainScreen`) requires
  `HMIMaster::readLastUserContext()` to load the persisted Last User Context
  through the persistence client (PCL). PCL needs the factory Persistence RCT
  data (`resource-table-cfg.itz`, `configurable-default-data.itz`, `/Data`
  factory tree); those files are **not shipped** in the emulator artifacts
  (verified: `find / -name '*.itz'` on the mounted rootfs = none). With
  `NAC_RT_FAKE_UNITS=1` the systemd-unit half is fixed (PCL now identifies the
  master as `ovip-sys-hmi-uifwkmasterprocess`), but the RCT lookup still fails
  (`Not RCT available for application`), so `mRequestedAppId` stays empty and
  the show never fires. `evidence/w6-luc-persist-1/NOTES.md`.
- Apps/Nav tiles remain **FAIL (0 px)**; no acceptance change.
  `vehicle_tested=false`, `installable=false`.

### Task C re-verification (2026-11-26 late evening, owner Mac)

`NAC_FULLOS_QUIET=1 python3 tools/stock_full_boot.py --with-display --timeout 1200
--frame-wait 240 --evidence evidence/w6-stock-stable3`:

- **FULL-OS WITNESS PASS**, `NAC_FULLOS_REPORT_DONE`,
  `NAC_FULLOS_FAILED_COUNT n=0` (0 failed units; 1 non-unit `sem_cfg` abort in
  `crashes.tsv`, same class as before), NACF stream connected, 6 frames, both
  WHD sidebars attach (LW=True RW=True), real stock carousel PNG
  (`frame-1920x720-seq5-seq5.png`). Clock/temperature text still absent (known
  W5 blocker, unchanged).

### Task B diagnostic (offscreen QPA)

`evidence/w6-offscreen-mac1`: `NAC_RT_LUC_SKIP_NSC=1
NAC_RT_QPA_PLATFORM=offscreen` (new combined-lane QPA knob, default unchanged).
The stock HMI runs but its ScreenManager reports every zone unavailable
(`NAC_RT_SCREENAREA_UNAVAILABLE zone=-2`, windows created at the offscreen
800x600 default), so no carousel-ready and no sidebar attach: offscreen is not
a viable route for the status-bar windows. Minimalegl remains the only lane
that attaches the sidebars, and its QQuickWindow-per-sidebar rendering problem
is unchanged. Status-line acceptance remains unmet; no fake UI.

## 2026-11-26 goal round 2 — Apps tile opens (persistence RCT recovered + data fixture)

The missing factory persistence data is now reconstructed as an open data
fixture rather than a blocker:

- Format recovered from the public Tizen IVI persistence source and verified
  against the shipped binaries: RCT/local DBs are SQLite with
  `LocalDB (ResourceID TEXT PRIMARY KEY, DataSize INTEGER, Data BLOB)`; a row's
  blob is the 212-byte `PersistenceConfigurationKey_s` (policy, storage, type,
  permission, max_size, responsible[64], custom_name[64], customID[64]).
- The write context's RCT path is `/Data/mnt-wt/<app>/shared_public/
  resource-table-cfg.itz` (GOT[600] = `gLinkedSharedPublicWtPath`), not the
  per-app root file; both are now seeded.
- `tools/make_rct_fixture.py` + `NAC_RT_SEED_RCT=1` seed the rows for
  `ERG_OVIP_HMI_LAST_APP_ID`, `..._VALID`, the HMI LUC file and the NSM
  ApplicationMode key.
- With a stable internal-app broker descriptor (`NAC_W1_ONCE=1`) the tile
  router's stock `sltMainScreenActive(<unit>)` records the app as the requested
  LUC app, and the app's own `sltAlive` makes the shipped master show it:
  **Apps tile open = PASS (pixels 4316, connected frame)**,
  `evidence/w6-app-lucshow-6/01-apps-open.png`.
- Remaining: HOME return after the LUC app owns the content zone (witness now
  clicks the real sidebar HOME icon), then the Nav tile and the full six-tile
  witness. `vehicle_tested=false`, `installable=false`.
