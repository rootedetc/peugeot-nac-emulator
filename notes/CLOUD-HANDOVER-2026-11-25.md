> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# MISSION — autonomous cloud takeover

You are the **lead engineer** taking over the Peugeot NAC Wave 4 emulator project
while the owner sleeps. You have a cloud sandbox, network access, and enough
resources to run QEMU and the witnesses yourself.

**Do not ask the owner for anything.** Make decisions, run experiments, commit
progress, and continue for hours. If something is genuinely impossible in this
sandbox, document the exact blocker, keep the other workstreams moving, and leave
a precise handover — but do not stop at the first obstacle and do not wait for
permission.

Repository: <https://github.com/rootedetc/peugeot-nac-emulator> (private)
Owner-authorized work. `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Never claim on-car or flashable proof.

---

## 0. Operating contract (read before touching anything)

1. **Work autonomously in cycles.** Plan 30–60 minute cycles:
   inspect state → pick the highest-value goal → dispatch/perform work → run a
   real witness → save evidence → commit/push → update the goal board.
2. **Keep `notes/ACTIVE-GOALS.md` current.** Create it if absent. It is your live
   board: goal, owner, status, next action, evidence/blocker. Update it every
   cycle. The owner may wake up at any time and must see the truth.
3. **One QEMU at a time.** Every boot goes through
   `sh tools/qemu_gate.sh <command>`. Hold the gate for the whole run; never
   background QEMU and release the gate early. Never kill another workstream's
   live QEMU unless it is demonstrably orphaned.
4. **Run real tests.** Do not infer a screen from a launch command or a D-Bus
   call. A tile PASS requires: console markers, `NAC_RT_STREAM_CONNECTED`, a
   non-black app frame above its threshold, a saved PNG, and HOME return.
5. **Commit/push at every milestone.** Subagents do not commit; the lead
   reviews/tests then commits. Keep `origin/main` current.
6. **No firmware/NAND/SWL writes.** QEMU is `snapshot=on`, rootfs read-only.
   Mocks provide data/services only; never patch shipped binaries/QML and never
   draw emulator UI to fake a pass.
7. **If blocked, switch.** Try the alternate path; keep static/build/research
   work flowing. Only stop for a truly unusable sandbox, with exact commands and
   errors in the final report.
8. **Use evidence, not memory.** Save console + PNG + JSON under
   `evidence/<workstream>/` and put the path in the goal board/handover.

---

## 1. Bootstrap the sandbox

```sh
git clone git@github.com:rootedetc/peugeot-nac-emulator.git
cd peugeot-nac-emulator
git checkout main && git pull
```

Assets are not in git. The private release tag **`boot-assets`** contains the
boot bundle and Zig toolchain; `dist/nac-boot-bundle.tar.zst` and
`emulator-rt/images/rt*.cpio.gz` are the local copies. Read `ASSETS.md`,
`FIRMWARE.md`, `RELEASE-ASSETS.md`.

```sh
python3 tools/check_assets.py
python3 tools/setup_remote.sh          # adapts to Linux; installs no-sudo QEMU
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
sh tools/check_host.sh
```

QEMU must be 10.x/11.x ARM. If the cloud cannot access the private release,
download the public firmware package from the NAC Wave 4 page in `FIRMWARE.md`
and build the derived tree; if that is impossible, do the static/decomp work
first and record the exact missing asset. Do not fabricate boot evidence.

Baseline smoke tests:

```sh
SIX_TILES=media python3 tools/six_tile_witness.py
SIX_TILES=phone python3 tools/six_tile_witness.py
python3 tools/fom_popup_witness.py
```

---

## 2. Mission goals (ranked, with acceptance)

### G1 — End-to-end emulation of the complete infotainment OS (primary)
Acceptance: one command boots the real firmware; real carousel + both sidebars;
status line shows clock/date/temperature; all six tiles open their shipped apps
and return HOME; vehicle/radio/nav/phone data are mocked through real interfaces;
no emulator-drawn UI. Stock-systemd lane reaches 0 failed units and a real HMI
frame.

**Current: 4/6 tiles PASS** (Media, Phone, Settings, Drive). Stock-systemd lane
PASS with carousel + real sidebars/status-bar art; clock/temp text empty.
Internet/Navigation blocked on screen registration. HmiAfwk provider unresolved.

### G2 — Test device models/guest scripts inside emulation
Acceptance: stock FOM popup injects arbitrary title/message/image; script page
applies/reverts; custom native/QML guest-script manager works without NAND writes.
**Current:** FOM PASS (`evidence/r28`); guest-script lane exists; native guest script
manager still planned.

### G3 — Cheapest hardware entry point
Acceptance: Pi Zero 2 W/raw-gadget image or equivalent, bench-tested first;
root telnet shell; car-reboot/car-telnet presets; restore stock.
**Current:** plan only; no hardware execution.

### G4 — Full widescreen CarPlay
Acceptance: real iPhone + car/bench, 1920×720 content, correct touch, reversible.
**Current:** not proven; needs phone + hardware. Do not conflate with AA.

### G5 — Wireless CarPlay
Acceptance: iPhone pairing over BT + WLAN transport, screen/touch works,
reversible; telecoding zone 2108 gate.
**Current:** not proven; needs phone + car/bench.

### G6 — Hidden/debug/developer surfaces
Acceptance: systematic D-Bus/QML/systemd/telecoding inventory with evidence and
reversibility; useful surfaces verified in the emulator first.
**Current:** FOM popup + diagnosis inventory started.

**Definition of done:** G1 acceptance passes and `tools/full_os_witness.py`
returns 0 with all six tiles + status line + stock lane; G2 guest-script manager usable
in the guest; G3–G6 have honest evidence or explicit hardware-blocked status.

---

## 3. Current state (checkpoint at handover)

Read `notes/END-TO-END-STATUS.md` for the full matrix.

**Working with evidence**
- Media: `evidence/r25`, `evidence/verify-media-hooks` (10,712 px).
- Phone: `evidence/r32`, `evidence/final-phone` (11,904 px, real Bluetooth UI).
- **Settings: `evidence/guard-settings/01-settings-open.png` (33,786 px).**
- **Drive: `evidence/guard-drive/01-drive-open.png` (22,428 px).**
- FOM popup: `evidence/r28`.
- Stock-systemd: `evidence/m5-20261125-004946` — multi-user, **0 failed units**,
  real carousel + real L/R WHD sidebars/status-bar art, NACF stream; the
  status-line group 0/1 SHM paths are written but clock/temp text is empty.
- Mock vehicle: `evidence/m2-vehicle` (sensor names, CarInfo clock, outside temp,
  master registers 18 signal ids).
- Radio UI frame: `evidence/m3-radio-audio` (20,978 px; station/RDS data partial).

**Critical technical findings**
- Settings/Drive SIGSEGV was `strlen(0x1)` from `libOvipLogger`:
  `pc=libc+0x79e00`, `lr=libOvipLogger+0x2dd4`.
  `libNacStrlenGuard.so` interposes `strlen`, returns 0 for low pointers, and is
  preloaded in the app/tile lane. Keep it.
- QSF DB declares `com.ovip.afw.HmiAfwk.*` as remote
  `c_busname=org.ovip.uifwk`, `c_bustype=dbus_system`. The ClientId wire form is
  `V:s:HMIInternalApplication` (QDBusVariant containing a `(s)` struct), not
  `v:s`. The typed broker sequence is correct but root introspection still shows
  only `/Public` and `/shutdownclient`; `/com/ovip/afw/HmiAfwk/*` is absent.
- With profile mock + master owner=1 + connman/WiFi mock ready,
  InternetApplication launches, gets the AFW reply, creates its EGL window,
  **never calls WiFi**, and registers **0** shm slots. The remaining gap is the
  app's HMI-framework/HmiAfwk path, not the network stack.
- `shm.screens.uifwk.ovip`: SysV segment 838,560 bytes, 1000 slots, 728-byte
  stride; helper `libNacShmShow.so` reads it and calls
  `org.ovip.uifwk /ScreenManagerServer org.ovip.uifwk.screenmanagerserver.requestShow(int32)`.
- Stock display: software-compose path condition-skips
  DisplayManager/DisplayConfiguration/SurfaceManager; sidebars/status art render.
  SurfaceManager crash is `WaylandMonitor` calling `wl_proxy_add_listener` on a
  null proxy (no winston/Vivante), not a fixable app bug.
- `com.ovip.uifwk.internalApplicationService` is owner=1 in the latest stock run;
  HMI Type=notify READY is still not observed.
- Status-line group 0/1 SHM records (`shared.hmicommon.syshmi.ovip`, 3213
  bytes, 357-byte records) can be written/inspected with
  `libNacStatuslineShm.so`; the QML text still does not load. A force helper
  (`libNacStatuslineForce.so`) calls `StatusLineApi::sltTimeGroupVisible`/
  `sltTemperatureGroupVisible`; its first boot was PARTIAL, so debug it next.
- No QEMU is left running at handover; the cloud sandbox starts clean.

---

## 4. P0 blockers and exact next actions

### P0-A — Publish/consume HmiAfwk and paint the status line (linchpin)
1. Reproduce a stable boot with `org.ovip.uifwk` owner=1 and HMI/carousel live.
   Profile mock is default-on; use `NAC_RT_PROFILE_MOCK=1` if needed.
2. Trace `libHmiAfwkService.so` in the HMI process:
   - does QSF `loadInterface("HmiAfwkService", ...)` succeed?
   - does `HmiAfwkService::createInstance` return `InternalAppImpl`/`SettingsImpl`?
   - is `ClientBrokerProxy`/ClientId valid?
   - is `/com/ovip/afw/HmiAfwk/*` expected remotely or locally?
3. Test the `V:s` ClientId sequence again on a master-up boot and correlate with
   master log (`setHMIInternalApplicationClient`, `sltHMIMasterInitialized`,
   `onUserChangeDetected`, `resendCachedStatusLineGroups`).
4. Use `libNacStatuslineShm.so` to inspect/write group 0/1 SHM records, then get
   the real QML Time/Temperature groups visible. Acceptance: PNG with actual
   clock and outside temperature.
5. If remote publication is impossible, implement the real client-side QSF /
   shared-memory path without patching shipped QML.

**Acceptance:** `IInternalApp`/`ISettings` not-available logs disappear; clock
and outside temperature text visible in a carousel PNG; no fake SHM-only claim.

### P0-B — Internet and Navigation tiles
1. Wait for/verify HmiAfwk; W4 has already ruled out connman/WiFi as the
   immediate cause.
2. Once the app registers a screen, read its slot/id from
   `shm.screens.uifwk.ovip`, call `requestShow(int32)`, capture a real 5560/5557
   frame.
3. Stage `nav-app-data-resource.tar.gz` (`PSA.NKS`) and mock GPS/positioning;
   start NavKitApp/GenKit; require a real nav frame.
4. If the app still has zero slots, capture its `wchan`, task wchans, D-Bus names
   and app log; compare with a working domain-show app (Media).

### P0-C — Stock readiness + clock text
- `com.ovip.uifwk.internalApplicationService=1` now; get the HMI Type=notify
  READY and group visibility.
- The stock status-line SHM records exist but QML text is empty; tie them to
  `StatusLineApi`/`GroupLoader.visibility`.
- Keep the software-compose path; DisplayManager name ownership is not required
  for sidebars/art, but document it.

### P1 — Radio/Audio data (deferred but useful)
- Finish `tunerTuneInformation`/`deserializeListMessages` and the `d1 04` poll
  guest script; capture AudioApp frame.

### P2 — Acceptance, docs, CarPlay
- `./run-full.sh` with all six tiles; `tools/full_os_witness.py`.
- `python3 tools/stock_full_boot.py --with-display`.
- CarPlay full/wireless: only with phone + car/bench; otherwise mark blocked.

---

## 5. Orchestration playbook

You are the lead. Use subagents aggressively but keep ownership clean.

Suggested workstreams (reuse the IDs from the notes):

| Stream | Owns | Deliverable |
|---|---|---|
W1 app-runtime | `hmi-start.sh`, `nac-tile-apps.sh`, `rt-start.sh`, `services.d/15` | Settings/Drive regression protection, HmiAfwk client path |
W2 vehicle-status | `guest-src` vehicle mock, `services.d/20` | CarInfo/clock/temp/vehicle data |
W3 radio-audio | radio/audio mock + `services.d/30` | radio/audio screens/data |
W4 nav-internet | `services.d/40`, `nac_shm_show.c` | Apps/Nav screen registration + `requestShow` |
W5 stock-os | `stock-overlay`, `stock_full_boot.py` | stock systemd + display/status |
W6 acceptance | witnesses, `run-full.sh`, docs | six-tile/full-OS PASS |

Rules for subagents:
- Give each one the exact goal, files it may edit, files it must not touch,
  acceptance markers, and the gate command.
- **One QEMU globally.** Give the gate to one runtime stream at a time; other
  subagents do static/build work and queue their boots.
- Tell them: no commit/push, no firmware/NAND/SWL writes, no shipped-QML/binary
  edits, evidence + concise report required.
- Review their diffs and run the acceptance yourself before committing.
- If an agent stalls >15–20 min on a boot, inspect whether it is a real timeout,
  a gate deadlock, or a bad test; kill only the orphan, preserve evidence.
- Prefer small bounded boots (`SIX_TILES=<one>`, `SIX_APP_WAIT=90`) over six-tile
  runs while debugging.

Keep a single build lock: `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` is
serialized; do not custom-repack the shared initrd behind other agents' backs.

---

## 6. Evidence/commands cheat sheet

```sh
# host checks, no QEMU
sh tools/check_host.sh

# one tile, fresh boot
NAC_RT_DLT=0 NAC_RT_HMI_TAIL=0 SIX_TILES=settings \
  sh tools/qemu_gate.sh python3 tools/six_tile_witness.py

# native UI injection
python3 tools/fom_popup_witness.py

# all six / acceptance
./run-full.sh --tiles media,phone,settings,drive,apps,nav

# stock systemd (headless / display)
python3 tools/stock_full_boot.py --timeout 1200
python3 tools/stock_full_boot.py --with-display --timeout 1800

# app crash trace
python3 tools/guest_ptrace.py settings --evidence evidence/sol-settings
```

Every run: capture console, PNG/PPM, summary JSON, and markers. Never claim a
screen from a marker alone.

---

## 7. Research cues

- Public NAC Wave 4 firmware: <https://sites.google.com/view/nac-rcc/system/nac/wave-4>
- Vendored third-party repos: `repos/VENDORED.md` (Arduino PSA diag, NAC
  updater, Android Auto fullscreen, browser experiment, firmware RE, USB
  overflow, ubi_reader, Stellantis config).
- GENIVI Node State Manager / Node Startup Controller; Qt 5.5 QML/QSF;
  Continental UIFwk/AppFwk; TomTom NavKit/GenKit.
- External references noted for later (likely not needed):
  - <https://github.com/Barracuda09/PyPSADiag>
  - <https://github.com/morcibacsi/psa-nac-browser-experiment>

Use web/GitHub/forum research when it saves a boot cycle, but verify claims in
the guest; do not copy unverified instructions into the repo.

---

## 8. Safety/legal invariants

- QEMU only `snapshot=on`; SD/rootfs read-only; no NAND/eMMC/SWL/USB flashing.
- No bootloader/OCOTP/HAB changes; no shipped binary/QML edits; mocks data only.
- No redistribution of the firmware or proprietary blobs; private repo only.
- On-car work is bench-first, stationary, 12 V, backup/restore telecoding; never
  while driving. CarPlay/vehicle claims require hardware evidence.

---

## 9. Start-now checklist

- [ ] Clone/pull; `check_assets`; install QEMU; `check_host`.
- [ ] Create `notes/ACTIVE-GOALS.md` from the G1–G6 list; add current blockers.
- [ ] Reproduce Media + Phone + Settings + Drive PASS (four fresh boots or the
      fast witnesses); confirm the guard is active.
- [ ] Reproduce stock-systemd `m5` PASS with sidebars/art.
- [ ] Dispatch W1 for HmiAfwk client path, W4 for Apps/Nav, W5 for stock
      statusline; keep one QEMU gate.
- [ ] Commit after each milestone; update the goal board and
      `notes/END-TO-END-STATUS.md`.
- [ ] Continue until G1 acceptance is green; leave a final report even if
      hardware-only goals remain.

**If you are unsure what to do next, pick the highest unchecked acceptance item
above, assign it to a subagent, and run the next bounded boot. Do not idle.**
