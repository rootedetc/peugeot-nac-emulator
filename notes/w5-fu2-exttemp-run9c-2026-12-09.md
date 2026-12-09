# L9 ext-temp run9C (post-B18) — `NAC_MOCK_EXT_TEMP_RAW` is LIVE on the wire (405 → bytes=117); master-side value line still no-claim

**Lane:** wave-5f2 · worktree `/private/tmp/nac-w5/fu2-l9c` · branch
`zeron/w5-fu2-l9c` (from `origin/main` `d9269a2a`).
**Run:** the L9 card (`notes/wave5-content-lanes-2026-12-09.md` §1 L9) with
`NAC_PROFILE_DET=1`, `$SLOT=6`, `SIX_EVIDENCE=/tmp/w5/ext9c-6`,
`SIX_BOOT_RETRIES=0`.
**Build (once, this worktree):** `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`
→ `emulator-rt/images/rt.cpio.gz` sha256
`75d754d06b47a5a78520f20776f8c203d48903ed00a85a82fb870f0651c8798a`.
**Gate:** `qemu-gate: acquired slot 6`; no QEMU or slot lock left after the run.
**Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/NAND/eMMC/SWL
byte was written; the run is `snapshot=on`.

```sh
cd /private/tmp/nac-w5/fu2-l9c && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=6 \
  NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SEED_RCT=1 \
  NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 NAC_MOCK_EXT_TEMP_RAW=117 \
  NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 NAC_PROFILE_DET=1 \
  SIX_TILES=media SIX_EVIDENCE=/tmp/w5/ext9c-6 SIX_BOOT_RETRIES=0 \
  sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Evidence: `evidence/wave5-exttemp-run9c-2026-12-09/` (console, marker extract,
B19 app-log exports incl. the full master log, B13 stub log, readouts, one PNG).

## 1. The B18 check (this run's precondition)

`guest lib rebuilt (always): libNacMockVehicle.so` in the build log; the lib
packed in the image, extracted from the cpio, is sha256
`b6f781b528d0a23c5428629609bbeeec3d11ec40bc0bb87f3f02f033259986b4` (the B18
rebuilt lib, `notes/b18-mock-vehicle-rebuild-2026-12-09.md`) and its strings
include `NAC_MOCK_EXT_TEMP_RAW`, `NAC_MOCK_VEHICLE_SENSOR_RENAME` and
`NAC_MOCK_VEHICLE_PEER_RELISTEN`. The knob is no longer inert.

## 2. Accept markers (line numbers in `console-final-end.log`)

| card marker | result | evidence |
|---|---|---|
| `NAC_MASTER_WAIT owned=1` | **PASS** | l.706 `owned=1 wait=11s attempt=1 pid=1297` (start l.664, no `START_FAILED`, no retry) |
| `NAC_PCL_SEED_READ … ERG_OVIP_AD4_BTEL_T_EXT_000 hex=01` **before** master start | **PASS** | l.489 `<` 664 (`SEED_DONE ok=1 fail=0` l.490) |
| `NAC_EXT_TEMP_AVAIL_SEED value=01` **before** master start | **PASS** | l.528 `<` 664 |
| post-start `registerFor`-bearing peer connection, cumulative `ids=` contains 405 | **PASS** | l.680 `SOCKADDR` → l.681 `PEER_CONNECT` → l.682 `CALL conn=peer … member=registerFor` → l.683/684 `REGISTER peer=1 on=1 n=18 total=18 ids=571,…,405,…` (all after 664) |
| `NAC_MOCK_VEHICLE_EXTRA id=405 …` | **N/A (absent)** | the mock logs `EXTRA` only for `NAC_MOCK_VEHICLE_SIGNALS` extras (`nac_mock_vehicle.c:1851`); this card passes none. The value source is recorded instead: l.474 `NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185 source=NAC_MOCK_EXT_TEMP_RAW` |
| master-side `CExtTemperature`/`TemperatureGroup` lines | **NOT CAPTURED** | see §3 |
| matching shipped status-line pixels | **NO_CLAIM** | `statusline_acceptance.py`: `shared_window_composition NO_CLAIM missing shared-layout marker`, `bright_text_pixels NO_CLAIM no shared-window swap frame was selected` (`summary.json statusline_acceptance` is null) |
| B13/B19 det exports | **PASS** | `guest-artifacts.json`: stub log exported (`NAC_PROFILE_MOCK_READY det=1 single_client=1`, 3 × anchored REGISTER-before-NOTIFY pairs, `det_notify_op1=3 det_notify_op2=3 skipped=0`, sha256 `bc5c2395…`); hmi group 14 files exported |

## 3. The value path

**Mock side (live).** Raw byte for 405 is now **117**, the requested value:

```
l.474 NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185 source=NAC_MOCK_EXT_TEMP_RAW
l.808 NAC_MOCK_VEHICLE_SEND call=60 path=sensor peer=1 id=405 sig=(iiay) len=1 bytes=117
l.826 NAC_MOCK_VEHICLE_SEND call=60 path=sensorserver peer=1 id=405 sig=(iiay) len=1 bytes=117
... 38 SEND lines for id=405, every one bytes=117
```

By the shipped encoding `(raw - 0x50) * 5` (185 tenths) that is **18.5 °C**,
group-formatted **19** (`ext_temperature_readout.py`: `mock_raw: 117`,
`mock_marker_tenths: 185`, `expected_tenths: 185`, `expected_display_c: 19`).
run9B sent `bytes=185` = 52.5 °C from the stale lib; that is fixed.

**Master side (not captured).** The B19 full export of
`/tmp/nac-hmi-master.log` (39 lines) is the interposer D-Bus trace, not the
master's Qt `QDebug`: it carries `getSockAddress` (l.8) and `registerFor`
(l.9) but no `CSensorFwkProxy`, `CExtTemperature`, `sltExtTemperature`,
`register signal list` or `TemperatureGroup` line. The combined HMI log has
only `SettingsSharedMemory::getExtTemperatureConfig : 2` (config, not value).
A second post-start peer connection (l.1566-1567) carries only
`getDrivingState` — the SensorPrivate handshake the card says to reject, not a
registration.

`ext_temperature_readout.py` on the full console:

```
status: fixture-but-not-available   accepted: False
fixture_marker l.541   master_register_405 l.696-697   mock_ready l.484
mock_temp_marker l.487 ['117','185']   pcl_read l.502 ['1','01']
observed_tenths: None
```

## 4. Verdict

**Owned boot + registration: PASS for this run.** `owned=1` (11 s, attempt 1),
det stub arm-live with anchored pairs, and 405 in the cumulative id list of a
post-start `registerFor` connection.

**Value path after the mock send: NO-CLAIM.** The mock now publishes the
intended raw 117, but the master-side consumer line is still not captured, so
no claim that `CExtTemperature` (and hence `TemperatureGroup`) received the
value is possible from this evidence. The status-line pixel third is NO_CLAIM
too (no shared-window frame in this witness shape).

The lane is **not a pass of the L9 card**: fixture + registration + mock value
are green; the master-consumption and pixel thirds are unproven.

## 5. Next discriminator

Capture the master's own `QDebug` (e.g. `QT_LOGGING_RULES` debug enable for the
master process, `NAC_MASTER_PRELOAD`, or a DLT export) and grep
`CExtTemperature|register signal list|Temperature recieved|TemperatureGroup`;
a statusbar-capture run shape is needed for the pixel third.
`python3 tools/ext_temperature_readout.py --check <run>` is the readout.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
