> **Source-of-record.** Consolidated and kept current in `GOALS.md`; live status in `notes/STATUS-2026-11-27.md`. The wording here is authoritative for the owner goals / Definition of Done.

# END-TO-END GOAL — entire NAC Wave 4 OS under QEMU

Status: **plan of record, 2026-11-24.** `vehicle_tested=false`,
`installable=false`, `installability_verified=false`.

The current emulator is a partial reconstruction: the HMI and a few apps run,
but Settings/Drive stall before their D-Bus names, the status line has no
clock/temperature, and radio/vehicle/network data are absent. This document
defines what "end-to-end" means, the architecture to get there, and the
workstreams that own it.

---

## 1. Definition of done

A single command boots the real firmware in QEMU and, without manual guest
commands, reaches a usable full HMI:

1. Real WHD carousel, both status bars, real clock/date and temperature text.
2. All six carousel tiles open their **shipped** app binaries and show a real
   app screen: Media, Phone, Navigation, Applications/Internet, Settings,
   Drive/Vehicle.
3. Sidebar HOME returns to the carousel; app switching and relaunch work.
4. Vehicle-dependent screens show **mock data** supplied through the same
   service interfaces the car uses (speed, gear, fuel/range, odometer,
   temperatures, doors, climate state, drive/eco data).
5. Radio/media show a mock tuner, station list, source list, and playback state;
   audio is a null sink unless a host audio bridge is added.
6. Phone shows the real “no phone connected”/paired-device states from a mock
   telephony/Bluetooth stack; CarPlay service state is visible but an actual
   iPhone session is explicitly out of scope.
7. Navigation reaches its real map/guidance screen with mock GPS and a local
   map dataset; Internet reaches its real primary panel with a mock connection.
8. All UI pixels still come from shipped binaries/QML. Mocks provide **data and
   services only**; they never draw or replace an app screen.
9. A machine-checkable acceptance run (`tools/full_os_witness.py`) captures a
   PNG + marker per screen and exits 0 only when all of the above pass.
10. Boot is snapshot-only (`snapshot=on`, read-only rootfs) and writes no
    NAND/eMMC/SWL. Reboot restores stock behaviour.

Out of scope for this goal: real CarPlay/wireless CarPlay with a phone, real
radio reception, real CAN traffic, NAND flashing, and on-car validation.

---

## 2. Baseline (2026-11-24)

| Area | State |
|---|---|
| HMI carousel, sidebars, touch | Working; Media and Phone render on demand (`evidence/r25`, `r32`) |
| Settings / Drive | App starts, creates EGL surface/pbuffer, never owns its bus or swaps (`r31`, `r33`) |
| Nav / Internet | No shipped domain show method; need master `requestShow(shmId)` (`r34`) |
| Status line | Frame art/Windows are real; clock/temperature data path absent |
| Vehicle data | Absent (no CAN/CarInfo feeding climate/drive/status line) |
| Radio/audio | Radio/Audio services not started; no mock tuner/source |
| Phone | PASS as “no phone connected”; HFC/Telephony started by the tile launcher |
| System lifecycle | NSM/NSC/systemd-user/master/AFW debug lane work; AFW uses a forged registration reply |
| Full systemd OS | Stock-systemd lane exists but does not run the full HMI/app matrix |

Evidence and blockers: `notes/RUNTIME-2026-11-24.md`,
`notes/SIX-TILE-SHOW-PATHS.md`, `notes/RE-STATUSLINE.md`, `notes/REAL-APPS.md`.

---

## 3. Architecture

```
QEMU sabrelite (real zImage + real rootfs, snapshot)
  ├─ real HMIInternalApplication (WHD carousel + sidebars, status line)
  ├─ real UIFwkMasterProcess / ClientBroker / ScreenManager / LUC
  ├─ NSM + NodeStartupController + systemd --user + LUC units
  ├─ real apps: Media, Phone, Settings, Drive, Climate, Radio, Audio, Nav, Internet
  ├─ real AFW/AEC (or the documented debug reply until the DB lane is fixed)
  └─ /tmp/nac/services.d/*.sh  ← mock/service hooks (new)
        ├─ mock vehicle/CAN provider  → CarInfo / vehicle data D-Bus
        ├─ mock date-time/settings    → status-line clock/temp
        ├─ mock tuner/audio           → Radio/Audio/Media services
        ├─ mock connman/GPS/map       → Internet/Nav
        └─ mock BT/telephony          → Phone (already reaches “no phone”)
```

The host bridge (`libNacStreamBridge.so`) still transports real EGL frames and
NACI input. The host viewer still composites app content into the WHD centre
because winston/Vivante cannot run; that is a documented host substitution,
not mock UI.

### 3.1 Two fidelity levels

* **Level A — diagnostic initramfs (current lane).** Start the real binaries
  from `rt-start.sh`; add mock services. Fastest path to all screens.
* **Level B — entire OS.** Boot the stock systemd rootfs (`rt-stock` lane),
  mask/replace hardware-only units, register the same mocks as system services,
  and let systemd own the full boot. This is the goal-of-record; Level A is the
  proving ground for each mock.

### 3.2 Mock rules

1. Mocks implement the **real interface** (D-Bus name/path/signature or QSF
   service) that the car provides; they do not patch app binaries or QML.
2. Mocks live in `emulator-rt/guest-src/` + `emulator-rt/guest/services.d/`.
3. Every mock prints `NAC_MOCK_*` markers and is reversible by not loading its
   hook.
4. No mock is allowed to paint pixels, replace QML, or answer a show method on
   behalf of an app.

---

## 4. Workstreams

### W0 — Runtime control and merge (lead)

* One QEMU at a time; `tools/qemu_gate.sh` wraps every boot.
* `start_service_hooks` in `rt-start.sh` sources `guest/services.d/*.sh` after
  the master is up (new foundation, already landed).
* Owns merges, evidence hygiene, final acceptance and `main` pushes.
* Acceptance: no overlapping QEMU; every witness leaves console + PNG + JSON.

### W1 — App bring-up: Settings and Drive (owner: app-runtime)

Why blocked: both create a real 1920×720 EGL surface/pbuffer, then never own
`com.ovip.interHMI.Communication.SettingsHMI` / `com.ovip.hmi.DriveService`
and never swap. This is app-side dependency startup, not the show path.

Tasks:
1. Capture `/proc/<pid>/wchan`, `/proc/<pid>/stack`, open fds and D-Bus names
   while the app is alive (serial is quiet with `NAC_RT_DLT=0`).
2. Start the stock dependencies the app expects before the app:
   - Settings: `AudioManager`/PulseAudio null sink, `UserProfileManager`,
     `DisplayConfigurationService`, `DispMgrDaemon`, settings data service,
     `date-and-time`, `HMISystemApplication`.
   - Drive: `CeaService`/`CeaClients`, `PpsApplication`, vehicle data service,
     `CarInfo`, display/vehicle providers.
3. If a provider is missing from the rootfs, write a QSF/D-Bus mock hook.
4. Keep Media/Phone passing; no regression.
5. Acceptance: Settings and Drive show real app screens; evidence markers
   `NAC_TILE_APP_SHOW via=domain` + `NAC_RT_STREAM_CONNECTED` + PNG.

### W2 — Vehicle data, climate, status line (owner: vehicle-status)

Tasks:
1. Inventory the real interfaces: `com.contiautomotive.carinfo`,
   `com.ovip.vehicle.dataservice`, `com.ovip.hmi.ClimateHMIService`,
   `com.ovip.afw.HmiAfwk.SettingsInterface`, `SystemConfigurationService`.
2. Build `mock_vehicle` (C/Zig, ARM) that owns the vehicle/engine data names and
   publishes mock values: ignition/run, speed 0–120, gear, fuel 62%, range 380
   km, odometer 42,123 km, coolant 90 °C, outside 18.5 °C, doors closed,
   climate 21 °C auto.
3. Feed CarInfo/DateTimeService so the HMI clock/date updates; feed Settings
   interface temperature/unit; feed Climate/Drive their state.
4. Hook: `20-vehicle-status.sh`; markers `NAC_MOCK_VEHICLE_*`.
5. Acceptance: status bar shows real clock/date and temperature; Climate/Drive
   data pages show mock values; no emulator-drawn text.

### W3 — Radio and audio (owner: radio-audio)

Tasks:
1. Start `AudioManager` (+ PulseAudio null sink), `AudioApp`, `RadioApp`,
   `CeaService`/audio adapter as required by the stock units.
2. Mock tuner/radio data service: FM band, station list, RDS text, presets,
   band switches; mock audio source metadata for Media.
3. Hook: `30-radio-audio.sh`; markers `NAC_MOCK_RADIO_*`, `NAC_MOCK_AUDIO_*`.
4. Acceptance: Radio and Audio screens render real QML with station/source
   lists; Media source list works; no sound hardware required.

### W4 — Navigation, Internet, and master show (owner: nav-internet)

Tasks:
1. Build `shm_screens` helper: read `shm.screens.uifwk.ovip` (728-byte slot
   stride, verified name/id layout), map a screen name to its `SharedMemoryId`,
   and call `org.ovip.uifwk /ScreenManagerServer requestShow(i)`.
2. Or prove the stock second-click/LUC path from the host and remove the need
   for the helper; document which path won.
3. Start NavKitApp + GenKit with `/media/datastore_rw/nav/navengine` staged, a
   mock map (`PSA.NKS` or a local tile set) and mock GPS/positioning.
4. Start/mock connman + `InternetApplication` service state; show the real
   Internet primary panel.
5. Hook: `40-nav-internet.sh`; markers `NAC_MOCK_NAV_*`, `NAC_MOCK_NET_*`.
6. Acceptance: Navigation and Applications tiles show real app screens with
   mock location/network state; no domain show method invented.

### W5 — Entire-OS systemd lane (owner: full-os)

Tasks:
1. Make the stock-systemd lane (`rt-stock.cpio.gz`) boot to multi-user with the
   private bus + NSM + master + HMI; document every unit that fails.
2. Mask hardware-only units and replace them with the W2–W4 mock services
   (same interfaces, systemd units/Generators).
3. Ensure the HMI/apps start from stock units, not `rt-start.sh`; keep a
   diagnostic fallback.
4. Acceptance: `./run-full.sh` boots stock systemd, reaches the HMI, and the
   W6 matrix passes without manual commands.

### W6 — Acceptance, performance, docs (owner: integration)

Tasks:
1. `tools/full_os_witness.py`: one boot, click all six tiles + Climate/Radio,
   assert markers/pixels/HOME, save PNG/log/JSON per screen, exit non-zero on
   any missing screen.
2. Measure click→frame latency and app launch time; add dirty-rect/partial-frame
   transport if the stream stalls.
3. One-command runner `run-full.sh` with `--mock all`, `--no-mocks` and
   `--level a|b`.
4. Update `README`, `PROJECT-GOALS`, `RUNTIME`, `EMULATION-GUIDE`; list every
   mock and its interface.

---

## 5. Milestones and gates

| Milestone | Content | Gate |
|---|---|---|
| M0 | Service-hook loader + QEMU gate | `start_service_hooks` sources hooks; one-lane evidence |
| M1 | Settings + Drive render; Media/Phone still pass | 4/6 tiles PASS |
| M2 | Mock vehicle + CarInfo + status line | clock/date/temp visible; Climate/Drive data |
| M3 | Radio/audio stack | Radio + Audio screens render with mock tuner |
| M4 | Nav/Internet master show | 6/6 tiles PASS with mock GPS/network |
| M5 | Stock-systemd full OS | `run-full.sh` boots without manual service commands |
| M6 | Acceptance + perf | `full_os_witness.py` PASS, latency recorded |

Each milestone requires: fresh-boot evidence directory, console log, summary
JSON, visual review of every claimed screen, and no regression of earlier
tiles.

---

## 6. Orchestration protocol

* **One QEMU at a time.** Wrap boots:
  `sh tools/qemu_gate.sh python3 tools/six_tile_witness.py ...`.
  If the gate is held, do static/build work and retry.
* **File ownership:** W1 may edit shared guest startup (`rt-start.sh`,
  `hmi-start.sh`, `nac-tile-apps.sh`, `prepare_rt.py`). W2–W5 add only their
  own `services.d/*.sh` and `guest-src` helpers; W0/lead wires shared changes.
* Agents do **not** commit or push; leave changes in the working tree and report
  files/markers. Lead commits and pushes.
* Every agent writes its own evidence under `evidence/<milestone>/` and a short
  report in `notes/`.
* No firmware/NAND/SWL writes; no modification of shipped binaries/QML.
* `NAC_RT_DLT=0` and `NAC_RT_HMI_TAIL=0` for automated boots; quiet serial is
  mandatory for reliable `extra.cmd`.

---

## 7. Immediate next actions

1. Land the service-hook loader (done) and QEMU gate (done).
2. W1 captures the Settings/Drive blocking syscall and starts the expected
   dependencies; target M1.
3. W2 builds the vehicle mock and proves clock/temperature; target M2.
4. W3 starts radio/audio; W4 builds the shm/requestShow helper and nav/internet
   mocks; W5 investigates the stock-systemd lane in parallel (static only until
   the runtime gate is free).
5. W6 builds `full_os_witness.py` and the one-command runner against the
   evolving lane.
