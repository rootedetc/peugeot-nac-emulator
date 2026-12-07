# Climate (G4/B4) — ownership verdict + injection plan, consolidated 2026-12-07

**Lane:** `zeron/fleet-climate-re` (lead-executed; OFFLINE static consolidation —
no QEMU, no gate lock, no `prepare_rt`, no firmware/QML/binary edit).
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Everything below is static RE consolidated
from two already-committed offline notes; runtime claims are explicitly
marked as open. Artifact SHA-256 pins and per-address evidence live in the
source notes and are not re-derived here.

**Sources:** `notes/re/climate-service-ownership-2026-12-06.md` (W11,
`zeron/orch-re-climate-svc`, full sha256 table + address bases:
`ClimateApplication` `c53c7bce…`, `libClimateHMIServiceAdaptor.so` `9aa05d6c…`
(VMA=file offset), `libClimateHMILib.so.1.0.0` `af55c62b…` (VMA−0x378b0000),
QSF DB `6aa34532…`, activation file `8b57e4da…`, policy `bf94cb58…`),
`notes/climate-feature-presence-2026-11-29.md` (21-flag table,
`tests/test_climate_feature_presence.py` 19 offline checks),
`notes/climate-handover-2026-11-29.md`.

---

## 1. Verdict (up front)

1. **The shipped climate app owns `com.ovip.hmi.ClimateService`** (bus name),
   object `/OClimateHMIService`, interface `com.ovip.hmi.ClimateHMIService`.
   `com.ovip.hmi.ClimateHMIService` is the *interface* name and a D-Bus
   activation alias only — never an owned name. The pre-2026-12-06 emulator
   lanes waited on / called the impossible name; that was a harness contract
   bug, now corrected on `zeron/orch-wave-climate-impl` (launcher, witness,
   home-bar all use `com.ovip.hmi.ClimateService` as dest, unchanged
   path/interface).
2. **Ownership happens at process startup, not at LUC show:**
   `ClimateApplication::main` (`0x19830`) → `CClimateHMIMain` ctor
   (`libClimateHMILib` `0x378d73a0`) → `initializeStatuslineAdaptorService()`
   (`0x378d6f30`) → `ClimateDataServiceRegister::registerService()`
   (`0x378d3ac8`) → QSF `getLocalServiceInterface("ClimateHMIServiceAdaptor",
   "continental.services.IClimateHMIServiceAdaptor")` (`0x378d34bc`, dlopen of
   the adaptor) → `QMetaObject::invokeMethod(stub,"createAdaptor")`
   (`0x378d3ddc`) → `ClimateHMIServiceStub::createAdaptor` (`0x6b5c`) →
   `bus.registerObject("/OClimateHMIService")` (`0x6bdc`) +
   `bus.registerService("com.ovip.hmi.ClimateService")` (`0x6d74`). Success
   log lines: `Interface found …`, `accessGranted: %1`, `invoking method
   createAdaptor of m_pClimateAdaptorPlugin`, `Service was registered over
   systemBus`, `DBus service config OK, create adaptor`.
3. **Guards that can silently stop ownership** (each with its log line):
   G2 `m_pServiceImpl is NULL` (`0x378d3b68`), G3 `m_pClimateAdaptorPlugin is
   NULL, AdaptorPlugin not initialized` (`0x378d3bd8`, QSF lookup/dlopen),
   G6 `registerService` rejected (`0x6d74`→`0x6d98`). D-Bus policy is NOT a
   gate: the active `etc/dbus-1/system.d` holds only `punch.conf` with
   `<allow own="*"/>`; the climate policy file sits in `system.d.closed`
   (not included).
4. **featurePresence (21 flags) never reads telecoding** — no `pcl*` import,
   no `ERG_*` reference in the app or `libClimateHMILib`. Flags are set in
   `ClimateApiLowerLayerOvip::initClimateFunctions()` (`0x378763ec…`) from
   adaptor members that the **vehicle/sensor plane** updates (`ST_CLIM_*` /
   `INFO_*` keys). The only real telecoding path
   (`libplf_coding_climatefunction.so`, `ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000`
   → `/opt/ovip/climate`) gates nothing in this build (its
   `ConditionPathExists` in the unit is commented out).

## 2. Mock injection points (interfaces the stock code uses)

Ordered by cheapest-first for a real climate frame:

| # | injection point | stock interface | notes |
|---|---|---|---|
| 1 | Bus-name ownership check + show call | dest `com.ovip.hmi.ClimateService`, path `/OClimateHMIService`, method `com.ovip.hmi.ClimateHMIService.sltShowClimateScreen(i)` NoReply (adaptor slot `0x5e78`) | harness fix only; already on `zeron/orch-wave-climate-impl` |
| 2 | Sensor plane | `com.contiautomotive.sensor` — the app registers 24 sensor ids in one call and issues ~3.5k `setSignals` writes (run5/6); the existing vehicle mock (`libNacMockVehicle`, opt-in `NAC_MOCK_VEHICLE_TAGIDS=1`) already serves this plane | this is the real data path into `ClimateApiLowerLayerOvip`; drives both values and (via adaptor members) the 21 presence flags |
| 3 | CFG plane keys (`ST_CLIM_*_CFG`, `INFO_AirQuality_CFG`) | adaptor getters read plane keys; **provenance of the CFG keys is UNKNOWN** (not telecoding per §1.4; possibly confstore/RCT read elsewhere in `libClimateHMILib`) — open question U1 below | needed for controls to appear; without it the screen may render with all controls hidden |

## 3. Open questions (unknowns, not claims)

- **U1:** where `ST_CLIM_*_CFG` / `INFO_*` plane keys are written from (which
  store, which reader in `libClimateHMILib`). Next observation: REA/objdump
  xrefs for the `ST_CLIM_AUTO_CFG` literal in `libClimateHMILib.so.1.0.0`
  (sha256 `af55c62b…`), or a runtime plane readout of the key ids.
- **U2:** whether the app actually owns the name in the emulator lane today —
  no kept run printed an ownership line (see §3.5 of the 12-06 note); G3/G6
  vs wrong-name-wait was never split at runtime.
- **U3:** the frame test — an app frame identical to the HMI/carousel mirror
  is NOT the AC screen and proves nothing for G4.

## 4. Runtime run plan (NEXT wave, needs a QEMU slot)

1. Build the payload containing the corrected launcher
   (`zeron/orch-wave-climate-impl` @ `44e02e95`; `python3 tools/prepare_rt.py`,
   full build — `NAC_RT_MINIMAL=1` compiles the crash reporter out but the
   launcher text is packed either way).
2. One gated boot, slot 10 (clear of lanes 1–8):
   `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=10 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1
   NAC_RT_MEM=512M sh tools/qemu_gate.sh python3 -u tools/climate_witness.py
   --out evidence/climate-2026-12-07/b4-run1 --secs 900 --luc-unit
   ovip-sys-veh-climate`
3. Read, in order:
   `NAC_MASTER_START_FAILED` (B8 stall → labelled no-claim, retry, never a B4
   result) → `NAC_TILE_CLIMATE_BUS expected=… alias=…` →
   `NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateService owned=0|1` (+ owner
   pid, introspection listing `sltShowClimateScreen`) → the app's own CLHM
   ownership lines (`Interface found` / `accessGranted` / `invoking method
   createAdaptor` / `Service was registered over systemBus` /
   `DBus service config OK`, or the G2/G3/G6 failure lines) →
   `NAC_TILE_APP_SHOW tile=climate` → frame PNG ≠ carousel mirror.
4. Decision table: owned_expected=1 + `DBus service config OK` → B4 closes
   (ownership was a name-contract error); owned_expected=0 +
   `m_pClimateAdaptorPlugin is NULL` → G3 (check `QT_PLUGIN_PATH`, QSF DB
   readability, dlopen error); owned_expected=0 + `invoking method
   createAdaptor` but no `DBus service config OK` → G6 (capture the
   `QDBusConnection` warning).
5. If ownership is green, drive the sensor plane with the mock vehicle
   (`NAC_MOCK_VEHICLE_TAGIDS=1` to map ids→names, then per-id values) and
   capture the first real climate frame; resolve U1 for the CFG keys so the
   controls are visible.

## 5. Reproduce (offline)

See §7 of `notes/re/climate-service-ownership-2026-12-06.md` (sha256 pins +
llvm-objdump 21.0.0 commands, ELF32 ARM, VMA bases above) and
`tools/climate_feature_presence.py` + `tests/test_climate_feature_presence.py`.

---
*No runtime claim is made by this note. vehicle_tested=false,
installable=false.*
