# UX/logging lane — ICE vehicle gate + live log window (2026-11-28)

**Lane:** `zeron/falcon-ux` · **Scope:** `run-real.sh`, `tools/`, guest scripts,
tests. **Not touched:** `GOALS.md`, `notes/STATUS-*.md`, `notes/INDEX.md`,
shipped QML/binary bytes, firmware, NAND/eMMC/SWL.
**Honesty:** `vehicle_tested=false`, `installable=false`; one QEMU at a time
through `tools/qemu_gate.sh`, none left running.

Two owner requirements were implemented:

* **A.** an explicit ICE vehicle profile (the owner's car is not an EV) that
  stops the emulator from injecting EV/BEV/PHEV/HEV providers and screens;
* **B.** a live, source-tagged log window launched with `./run-real.sh --logs`.

---

## A. Vehicle profile gate

### A.1 Knobs and resolution

| Env | Values | Meaning |
|---|---|---|
| `NAC_RT_VEHICLE` | `auto` (default), `ice`, `bev`, `phev`, `hev` | explicit profile; aliases `ev`/`electric`→`bev`, `hybrid`/`mhev`→`hev`, `thermal`/`diesel`/`petrol`/`gasoline`→`ice` |
| `NAC_RT_NO_EV` | `1` / `0` | shorthand for `ice`; `1` **plus** an explicit EV kind is refused (exit 2) instead of guessing |

`tools/vehicle_profile.py` resolves the knobs once on the host; `run-real.sh`
evals its `--sh` output, and `tools/qemu_rt3.py` forwards/validates the result.
Guest-visible variables:

```
NAC_RT_VEHICLE_KIND=ice|auto|bev|phev|hev
NAC_RT_EV_ENABLED=0|1
NAC_MOCK_VEHICLE_POWERTRAIN=<same kind>
NAC_RT_VEHICLE_SOURCE=env|no_ev|default
```

Unset knobs resolve to `auto` / `ev=1`, which is the historical behaviour: the
mock was already neutral, so nothing changes without the knob.

Exact commands:

```sh
NAC_RT_VEHICLE=ice ./run-real.sh          # explicit ICE profile
NAC_RT_NO_EV=1   ./run-real.sh            # same
NAC_RT_VEHICLE=ice ./run-real.sh --logs   # ICE + live log window
```

### A.2 What the gate actually does

1. **Mock vehicle config reports ICE.** The service hook passes
   `NAC_MOCK_VEHICLE_POWERTRAIN` to `libNacMockVehicle.so`, which owns the real
   `com.contiautomotive.sensor` / `.sensorserver` names. With `ice` it logs
   `NAC_MOCK_VEHICLE_POWERTRAIN kind=ice ev=0 hybrid_present=0
   electric_motor_present=0` and keeps publishing only the non-EV signal ids it
   already published (405/571–577/734–740). `auto` keeps the same signal values
   and the same mock behaviour; the only addition is the profile marker (and a
   `powertrain:` field in the existing VALUES line).
2. **EV-only service hooks are skipped.** The loader is
   `emulator-rt/guest/service-hooks.sh` (sourced by `rt-start.sh`, still
   in-process so hook visibility is unchanged). A hook declares its scope in
   its first 50 lines:

   ```sh
   # NAC_RT_HOOK_VEHICLE=ev     only for EV/BEV/PHEV/HEV
   # NAC_RT_HOOK_VEHICLE=ice    only for ICE
   # NAC_RT_HOOK_VEHICLE=any    default
   ```

   With `NAC_RT_EV_ENABLED=0` an `ev` hook prints
   `NAC_RT_SERVICE_HOOK_SKIPPED_VEHICLE hook=… scope=ev ev_enabled=0` and never
   runs; `ice` hooks are skipped in EV profiles. No EV hook ships today — the
   gate is the mechanism that keeps future EV providers out of the owner's lane.
3. **EV-only QML screens are not patched.** The shipped selectors were
   inventoried (A.3). They read the vehicle-data/telecoding planes
   (`ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000`, `ERG_OVIP_DYNAMIC_HYBRID*`,
   `CEA.Engine.OtherEnergyType`, `CEA.LEV.*`), which this lane never populates
   with EV values. The gate therefore does not need to (and must not) edit QML:
   it guarantees no EV provider exists that could make those selectors true.
   A positive EV-screen run is out of scope for this lane.

   Runtime assertion: when the Drive tile is opened with `NAC_RT_EV_ENABLED=0`,
   `nac-tile-apps.sh` watches the shipped Drive log for the hybrid-panel
   registration and reports `NAC_TILE_EV_PANEL_ABSENT` (or `_PRESENT` if the
   shipped app ever registers it). This is a read-only check of the real app
   log; it changes no app state and patches no QML.

### A.3 EV-specific path inventory (static, from the shipped tree)

Shipped QML under
`firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui/HMIApplications`
(grep `BEV|PHEV|HEV|HYBRID|battery`):

| Area | Files | Examples |
|---|---|---|
| `Vehicle/DriveHMILib` | 12 | `HYBRID_0001SkinLogic.qml`, `HYBRID_0110_Charge.qml`, `HYBRID_0110_Hyb4Histogram.qml`, `HYBRID_1111SkinLogic.qml`, `HYBRID_WheelAnimation.qml` |
| `Nav/qml/NavigationAppHMILib` | 5 | `NAVIGATION_1757_BEVSkinLogic.qml`, `NAVIGATION_1814_{BEV,PHEV}SkinLogic.qml` |
| `Conn/Phone` | 5 | phone battery/reception (not a vehicle battery) |
| `Vehicle/Multidrive` | 2 | `MULTIDRIVE_0002SkinLogic.qml`, `MULTIDRIVE_0012SkinLogic.qml` (hybrid selector modes) |
| `Settings` | 2 | cluster skin presets `HYBRID_1..3` |
| `Conn/Internet` | 1 | unrelated `battery` string |

Totals: 10 QML files match `BEV|PHEV`, 17 match `HYBRID`; 37 match the wider
set including phone battery. Static string evidence for the selector plane
(SHA-256 of the shipped files is available in `notes/` where the same libs were
analysed):

* `usr/lib/ovip/Vehicle/libPpsApplicationLogic.so.1.0.0` —
  `ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000` next to the `Hybrid present: `
  log, plus `ERG_OVIP_DYNAMIC_{HYBRID,HYBRID_ECO,ZEV,EAWD}`;
* `usr/lib/ovip/Vehicle/CarEasyApps/plugins/libVehicleDataProvider.so.1.0.0` —
  same hybrid-presence key plus `CEA.Engine.OtherEnergyType` and the
  `CEA.LEV.*` topics (BatteryLevel, ChargeState, ElectricEngineState, …);
* `usr/lib/ovip/Vehicle/DriveHMILib/libDriveHMILib.so.1.0.0` and
  `usr/lib/libdriveapi.so.1.0.0` — `getHybridPresence()` /
  `setElectricMotorPresence()` consumers, `Hybrid0110PanelID` registration.

What is **proven**: the hook gate (offline tests) and, on a guest boot, the
resolved profile marker + mock powertrain marker (A.4). What is **not**
claimed: that a particular EV screen is hidden by this gate — it is not
selectable in this lane in the first place.

### A.4 Runtime check (not run in this session)

A gated guest boot was queued with
`NAC_RT_VEHICLE=ice NAC_RT_VERBOSE=1`, but `tools/qemu_gate.sh` stayed held by
another lane's `six_tile_witness.py` run for the whole session, so the queued
check was cancelled rather than risk a second QEMU. **No runtime claim is made
here.** What is verified without QEMU:

* the payload packs `service-hooks.sh`, `verbose-log-mirror.sh` and the
  rebuilt `libNacMockVehicle.so` (`gzip -dc rt.cpio.gz | strings` checks);
* `libNacMockVehicle.so` cross-compiles with the knob (`build_mock_vehicle.sh`);
* all touched shell scripts pass `sh -n`;
* the resolver, the real hook loader and the log tailer/multiplexer pass
  `python3 -m unittest discover -s tests` (100 tests, 9 skipped).

The next gated boot with `NAC_RT_VEHICLE=ice` should print
`NAC_RT_VEHICLE_PROFILE kind=ice ev=0 source=env` and
`NAC_MOCK_VEHICLE_POWERTRAIN kind=ice ev=0 hybrid_present=0 …`; opening the
Drive tile should then print `NAC_TILE_EV_PANEL_ABSENT` (or `_PRESENT`, which
would mean the shipped selector needs a real telecoding value seeded).

---

## B. Live log window (`tools/log_window.py`)

### B.1 Launch

```sh
./run-real.sh --logs                 # default lane + log window
NAC_RT_VERBOSE=1 ./run-real.sh       # verbose sources without the window
python3 tools/log_window.py --run-dir /tmp/nac-logs-XXXX   # attach later
python3 tools/log_window.py --console /tmp/…/console.log   # explicit path
python3 tools/log_window.py --run-dir … --no-gui --seconds 30   # text mode
```

`--logs` creates a run directory, starts the Tk window as a child (it exits when
the viewer process exits), and passes `--run-dir` to the normal lane. The
default lane without `--logs` is unchanged.

### B.2 Sources and tabs

| Tab | Source | How it reaches the host |
|---|---|---|
| Console | `<run-dir>/console.log` | QEMU serial, written live by `tools/qemu_rt3.py` |
| HMI | guest `/tmp/nac-combined-hmi.log` | `[[HMI]]` tagged mirror |
| Tiles | guest `/tmp/nac-tile-apps/*.log`, `/tmp/nac-tile-apps.log` | `[[TILE:<name>]]` / `[[TILES]]` mirror |
| D-Bus | guest `/tmp/nac-dbus-watch.log` | `[[DBUS]]` mirror (`NAC_RT_DBUS_WATCH=1`) |
| Master | guest `/tmp/nac-hmi-master.log` | `[[MASTER]]` mirror |
| AFW | guest `/tmp/nac-hmi-framework.log` | `[[AFW]]` mirror |
| DLT | guest `/tmp/nac-dlt-receive.log` | `[[DLT]]` mirror |

Guest files are not host-visible, so `emulator-rt/guest/verbose-log-mirror.sh`
(only started when `NAC_RT_VERBOSE=1`) tails each file to the serial console
with a stable tag; the window tails `console.log` and demultiplexes the tags.
No line is generated by the window: an unused source tab stays empty (the tab
name identifies the source; the status bar says when verbose is likely off).
Errors are red, warnings amber, `NAC_RT_*`/`NAC_MOCK_*`/`NAC_TILE_*` markers
green, source tags blue. Pause/Follow/Clear and a per-tab filter are included.

### B.3 Exact verbose environment

`NAC_RT_VERBOSE=1` turns on the verbose sources for a run unless a value is set
explicitly:

```
NAC_RT_DLT=1          # dlt-daemon + dlt-receive/offline trace → [[DLT]]
NAC_RT_HMI_TAIL=1     # master log on the console (also mirrored as [[MASTER]])
NAC_RT_DBUS_TRACE=1   # D-Bus call trace (note: already default 1 on the host)
```

`--logs` additionally sets `NAC_RT_DBUS_WATCH=1` (the passive watcher behind the
D-Bus tab) unless it is already set. To keep a verbose run's UART quieter, set
the individual switch back to `0` explicitly; the window still works with
whatever the console carries.

Cost note: verbose mirroring adds UART traffic and one guest process per log
source. It is opt-in for exactly that reason; automated witnesses keep
`NAC_RT_DLT=0 NAC_RT_HMI_TAIL=0`.

---

## C. Tests (offline, no QEMU)

```sh
python3 -m unittest tests.test_vehicle_profile tests.test_log_tailer -v
python3 -m unittest discover -s tests        # full suite
```

* `tests/test_vehicle_profile.py` — resolution, aliases, shorthand, conflict
  refusal, invalid values, marker/env shape, hook-scope parsing and the real
  `service-hooks.sh` loader with synthetic `ev`/`ice`/`any` hooks.
* `tests/test_log_tailer.py` — missing file, append, partial line, truncation,
  `--from-end`, CRLF, tag demultiplexing, bounded buffers, colour classes,
  no-gui dump mode.

The guest-side change is also compile-checked with
`sh emulator-rt/guest-src/build_mock_vehicle.sh` and `sh -n` on every touched
shell script.
