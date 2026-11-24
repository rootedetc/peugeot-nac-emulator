# CLOUD HANDOVER — Peugeot NAC Wave 4 emulator / full-OS goal
**Date:** 2026-11-25 · **Repo:** https://github.com/rootedetc/peugeot-nac-emulator (private)
**Owner-authorized work.** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing has run on a car or is flashable.

You are taking over an active, partially completed emulator project. Continue
autonomously: dispatch subagents, research upstream projects/forums/Qt/GENIVI
docs, fix the remaining blockers, and push commits. Do not stop at a status
report.

---

## 1. Start here

```sh
git clone git@github.com:rootedetc/peugeot-nac-emulator.git
cd peugeot-nac-emulator
git checkout main && git pull
```

Read, in order:

1. `notes/END-TO-END-GOAL-2026-11-24.md` — plan of record, architecture, mocks,
   milestones, ownership.
2. `notes/END-TO-END-STATUS.md` — current pass/fail matrix and next steps.
3. `notes/W6-ACCEPTANCE.md` — exact evidence contract.
4. `notes/RUNTIME-2026-11-24.md`, `notes/SIX-TILE-SHOW-PATHS.md`.
5. `notes/W1-APP-RUNTIME.md`, `W3-RADIO-AUDIO.md`, `W4-NAV-INTERNET.md`,
   `W5-FULL-OS.md`, `FOM-POPUP-RUNBOOK.md`.
6. `notes/RE-HMIAFKW.md`, `RE-STATUSLINE.md`, `RE-REGDONE.md`, `REAL-APPS.md`.

The private repo contains all code/notes/evidence/third-party repos. The real
firmware/images are **not in git** (see `ASSETS.md`, `FIRMWARE.md`). The private
release tag **`boot-assets`** has the ~259 MB boot bundle and Zig toolchain;
`dist/nac-boot-bundle.tar.zst` + `emulator-rt/images/rt*.cpio.gz` are the local
copies. Verify with `python3 tools/check_assets.py`; build with
`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`. QEMU 11.x ARM is required;
`tools/install_qemu_local.sh` / `tools/setup_remote.sh` install it without sudo
where possible. If the cloud box cannot fetch the private release, ask the owner
for the bundle; do not fake firmware evidence.

---

## 2. Current state (checkpoint `main` HEAD at handover, 2026-11-25)

### Working, with evidence
- Real combined HMI lane: carousel, sidebars, touch/NACI, Media and Phone.
- **Settings tile PASS** — `evidence/guard-settings/01-settings-open.png`
  (33,786 px, SettingsHMI, HOME).
- **Drive tile PASS** — `evidence/guard-drive/01-drive-open.png`
  (22,428 px, DriveService, HOME).
- **FOM native popup PASS** — stock `FORGE_0007SkinLogic.qml`, visible over the
  carousel (`evidence/r28`).
- **Stock-systemd entire-OS lane PASS** — systemd multi-user, 0 failed units,
  real HMI carousel + real L/R WHD sidebars/status art, NACF stream
  (`evidence/m5-20261125-004946`, `m5-20261124-233616`). The status-line
  group 0/1 SHM paths are written, but clock/temp text still does not paint.
- Mock vehicle/CarInfo: sensor names, advancing clock, outside temp 18.5 C,
  master registration of 18 signal ids (`evidence/m2-vehicle`).
- Real RadioApp frame (20,978 px) and mock tuner protocol
  (`evidence/m3-radio-audio`); station/RDS parsing incomplete.
- Headless runner, six-tile/FOM witnesses, QEMU gate, service hooks.

### Current six-tile matrix
| Tile | Status |
|---|---|
Media | PASS |
Phone | PASS |
Settings | PASS (logger guard) |
Drive | PASS (logger guard) |
Applications/Internet | **blocked**: app runs; `shm.screens.uifwk.ovip` has 0 slots; no `requestShow` id/frame |
Navigation | **blocked**: same, plus map/GPS staging |

### The two critical findings
1. **Settings/Drive SIGSEGV was `strlen(0x1)` in the stock OVIP logger**:
   `pc=libc+0x79e00`, `lr=libOvipLogger+0x2dd4`. `libNacStrlenGuard.so`
   interposes `strlen` and returns 0 for low pointers; preloaded in the app/tile
   lane. Keep this guard; it fixed both apps.
2. **Master/HmiAfwk:** QSF DB declares `com.ovip.afw.HmiAfwk.*` as remote
   `c_busname=org.ovip.uifwk`, `c_bustype=dbus_system`. The ClientId wire form is
   a QDBusVariant containing a `(s)` struct, i.e. `V:s:HMIInternalApplication`
   (`libNacDbusCall.so`), not `v:s`. Sending the typed sequence
   (`allocateBroker`, `sltStartSession(HmiSessionState,HmiSessionState,b:1)`,
   `sltInitializationDone`, `setHMIInternalAppId`, LUC/groups) still leaves root
   introspection with only `/Public` and `/shutdownclient`; `/com/ovip/afw/...`
   remains missing. The profile mock can make `org.ovip.uifwk` owned and the
   carousel stable, but not publish the adaptors.

---

## 3. Priority work for you

### P0 — Master/HmiAfwk and status-line text
This is the linchpin for Apps/Nav, status-line clock/temperature, and likely
other services.
- Reproduce a boot where `org.ovip.uifwk` is owned **and** HMI is stable:
  profile mock is now default-on in `hmi-start.sh`; W1 isolated boot had
  `NAC_RT_PROFILE_MOCK_STARTED` + `W1V_MASTER wait=0`.
- Capture HMI log for `IInternalApp interface is not available!`,
  `ISettings interface is not available!`; check whether
  `libHmiAfwkService.so` maps and whether `HmiAfwkService::createInstance`
  returns `InternalAppImpl`/`SettingsImpl`.
- Try the typed `V:s` sequence from a stable master, then inspect
  `/com/ovip/afw/HmiAfwk/InternalAppInterface` and `/SettingsInterface`.
- If remote publication is impossible, determine the real **local QSF plugin /
  shared-memory** path and make the HMI consume it (without patching QML).
- Acceptance: a PNG with actual clock and outside-temperature text; no claim
  from sidebar art or an empty SHM record.

Useful non-goal: `evidence/m5-20261125-004600` writes `NAC_STATUSLINE_SHM` group
0/1 records with the stock QRC paths but no text; the next step is getting the
group QML/visibility to consume them.

### P0 — Apps/Internet + Navigation
- W4 already ruled out connman/WiFi as the immediate cause: with the master
  owner=1, connman ready and WiFi mock ready, InternetApplication launches,
  gets the AFW reply, creates its EGL window, **never calls the WiFi mock**, and
  registers **0** shm slots. The remaining gap is the app's HMI framework base /
  HmiAfwk QSF objects, not the network stack.
- Once an app registers, read `shm.screens.uifwk.ovip` (838,560 bytes, 1000
  slots, 728-byte stride; key
  `/tmp/qipc_sharedmemory_shmscreensuifwkovipb4424ae3307651d0fc9d5072130063d22ed0d111`)
  and call `org.ovip.uifwk /ScreenManagerServer
  org.ovip.uifwk.screenmanagerserver.requestShow(int32)`.
- Nav: stage `nav-app-data-resource.tar.gz` (`/media/nav/map/PSA.NKS`), mock
  GPS/positioning; start NavKitApp/GenKit; require a real 5557 frame.

### P1 — Stock display/status readiness
- Stock sidebars/status art render; `DisplayManager`/`DisplayConfigurationService`
  names are owner=0 because their wayland/zone handshake cannot run; the
  software-compose path condition-skips them. This is acceptable if the
  acceptance is visual, but status-line text still needs the HmiAfwk/group path.
- `SurfaceManager` SIGSEGV: `WaylandMonitor` calls `wl_proxy_add_listener` on a
  null proxy (no winston/Vivante); software-compose path avoids it. Do not
  "fix" by patching shipped QML/binaries.
- HMI Type=notify READY is not observed although the process/frame are live;
  `com.ovip.uifwk.internalApplicationService` is now owner=1 in
  `evidence/m5-20261125-004600`. Use this to get group visibility.

### P2 — Finish acceptance and later items
- Run all six tiles on the stable defaults (currently 4/6 PASS), then the stock
  lane. Only PASS with PNG + markers + console.
- Radio/Audio data parsing (tunerTuneInformation, `d1 04` poll, station/RDS)
  and AudioApp frame are deferred.
- CarPlay fullscreen/wireless are deferred until a phone + car/bench is
  available; do not claim them.
- Hidden/debug inventory: continue D-Bus/QML/systemd/telecoding audit.

---

## 4. Orchestration rules

- **One QEMU at a time.** Wrap every boot:
  `sh tools/qemu_gate.sh <command>`. Hold the gate for the whole run; do not
  background QEMU. `.qemu-rt.lock` also enforces this.
- Use `tools/six_tile_witness.py` with `SIX_TILES=...`, `NAC_RT_DLT=0`,
  `NAC_RT_HMI_TAIL=0`; use `SIX_HMI_RECLICK=1` for nav/apps if needed.
- `rt-start.sh` sources `emulator-rt/guest/services.d/*.sh` after the master is
  up. Each workstream adds its own hook; do not pile edits into shared startup
  without testing the carousel.
- `tools/build_mocks.sh` + `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`
  rebuilds the shared image (serialized build lock).
- File ownership: W1 owns shared app/startup (when active); W2 vehicle/status;
  W3 radio/audio; W4 nav/Internet; W5 stock-systemd; W6 acceptance. Subagents
  should not commit/push; the lead merges after tests.
- Every claimed screen needs: console markers, `NAC_RT_STREAM_CONNECTED`, a
  nonblack app frame above its threshold, saved PNG, and HOME return.
- QEMU is `snapshot=on`, rootfs read-only. No NAND/eMMC/SWL writes, no shipped
  binary/QML edits, mocks only data/services.
- Evidence per run under `evidence/<workstream>/` and the matching `notes/W*.md`;
  update `notes/END-TO-END-STATUS.md`.

## 5. Research / references

Existing vendored repos: `repos/VENDORED.md` (Arduino PSA diag, NAC updater,
Android Auto fullscreen, browser experiment, firmware RE, USB overflow,
ubi_reader, Stellantis config). Public firmware page:
<https://sites.google.com/view/nac-rcc/system/nac/wave-4> (44.07.33.32).
Useful upstream reading: GENIVI Node State Manager / Node Startup Controller,
Qt 5.5 QML/QSF, Continental UIFwk/AppFwk patterns, TomTom NavKit/GenKit.

Note these for later (likely not needed):
- <https://github.com/Barracuda09/PyPSADiag>
- <https://github.com/morcibacsi/psa-nac-browser-experiment>

## 6. Definition of done (unchanged)

All six tiles open their shipped apps with real UI; clock/date/temperature
visible; vehicle/radio/nav/phone data mocked through real interfaces; stock
systemd boot with no failed units; `tools/full_os_witness.py` PASS; snapshot-only
and reversible. CarPlay and on-car proof are explicitly out of scope until
hardware is available.

Start with P0 master/HmiAfwk, then Apps/Nav, then statusline, then acceptance.
