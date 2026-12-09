# L9 ext-temp run9B (`NAC_PROFILE_DET=1`) — owned boot: master registers 405; value path still no-claim

**Lane:** wave-5f slot 8 · worktree `/private/tmp/nac-w5/fu2-l9` · branch
`zeron/w5-fu2-l9` (from `origin/main` `3ba3a57f`).
**Run:** the L9 card (`notes/wave5-content-lanes-2026-12-09.md` §1 L9) with
`NAC_PROFILE_DET=1` instead of `0`, `$SLOT=8`, `SIX_EVIDENCE=/tmp/w5/ext9b-8`,
`SIX_BOOT_RETRIES=0`.
**Build (once, this worktree):** `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`
→ `emulator-rt/images/rt.cpio.gz` sha256
`ac6f1a11837e6d90f12d30700121d9d3dbb78364ce8aa909fac9ff4133274fca`.
**Gate:** `qemu-gate: acquired slot 8`; no QEMU or slot lock left after the run.
**Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/NAND/eMMC/SWL
byte was written; the run is `snapshot=on`.

```sh
cd /private/tmp/nac-w5/fu2-l9 && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 \
  NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SEED_RCT=1 \
  NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 NAC_MOCK_EXT_TEMP_RAW=117 \
  NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 NAC_PROFILE_DET=1 \
  SIX_TILES=media SIX_EVIDENCE=/tmp/w5/ext9b-8 SIX_BOOT_RETRIES=0 \
  sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Evidence: `evidence/wave5-exttemp-run9b-2026-12-09/` (console, marker extract,
B13 exports, readouts, two PNGs).

## 1. Accept markers (line numbers in `console-final-end.log`)

| card marker | result | evidence |
|---|---|---|
| `NAC_MASTER_WAIT owned=1` | **PASS** | l.701 `owned=1 wait=9s attempt=1 pid=1294` (start l.663, no `START_FAILED`, no retry needed) |
| `NAC_PCL_SEED_READ key=ERG_OVIP_AD4_BTEL_T_EXT_000 … hex=01` **below** master start | **PASS** | l.484 `<` 663 |
| `NAC_EXT_TEMP_AVAIL_SEED value=01` **below** master start | **PASS** | l.499 `<` 663 |
| post-start `registerFor`-bearing peer connection, cumulative `ids=` contains 405 | **PASS** | l.676 `PEER_CONNECT` → l.677 `CALL conn=peer … member=registerFor` → l.678/679 `REGISTER peer=1 n=18 total=18 ids=571,…,405,…` (all after 663) |
| `NAC_MOCK_VEHICLE_EXTRA id=405 …` | **N/A (absent)** | the mock logs `EXTRA` only for `NAC_MOCK_VEHICLE_SIGNALS` extras; the card passes none. The wire equivalent is present: 38 × `NAC_MOCK_VEHICLE_SEND … id=405 … bytes=185` |
| master-side `CExtTemperature`/`TemperatureGroup` lines | **NOT CAPTURED** | none in the console; preflight dumped only `tail -20` of the 38-line master log (D-Bus interposer trace) and the guest `/tmp/nac-hmi-master.log` died with the run |
| matching shipped status-line pixels | **NO_CLAIM** | `tools/statusline_acceptance.py --require both`: `shared_window_composition NO_CLAIM missing shared-layout marker`, `bright_text_pixels NO_CLAIM no shared-window swap frame was selected`. Only attach markers exist (l.3970–4104); there is no `NAC_RT_STATUSBAR_FRAME` swap frame in this witness shape |
| B13 det edges (`guest-artifacts.json` + `guest-logs/nac-profile-mock.log`) | **PASS** | `NAC_PROFILE_MOCK_READY det=1 single_client=1`; 3 × `REGISTER … order=before_notify` → `NOTIFY op=1 … since_register=15` → `op=2 … since_register=45`; `SIX_PROFILE_STUB_COUNT … skipped=0` |
| `SENSOR_RENAME_ARMED` absent | **PASS** | absent (no `SENSOR_RENAME_*`/`PEER_RELISTEN_*` line) |

## 2. Verdict

**Registration: proven for this owned boot.** The run9A no-claim asked for an
owned boot to read the 405 chain; this run has one (`owned=1` at 9 s, DET stub
arm-live with anchored REGISTER-before-NOTIFY pairs), and the master's
`CSensorFwkProxy::reconnectToService` registration is observable:
`registerFor` on a new peer connection after master start with **405 in the
cumulative id list**. That is a data-path fact, not a value or pixel fact.

**Ext-temp value path: NO-CLAIM.** The master-side value chain
(`CExtTemperature::SM` state/availability → `TemperatureGroup`) was not
captured, no `Temperature recieved/formated` line exists, and the status-line
pixel stage cannot be measured in this witness shape. One HMI signal shows the
outside-temperature group being *shown* (`sgnShowStatusLineGroup …
SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`, l.1801) — a group show,
not a value.

**The lane is not a pass of the L9 card:** the fixture and registration third
is green; the value/pixel third is unproven.

## 3. Findings that change the next run

1. **`NAC_MOCK_EXT_TEMP_RAW=117` was inert (B18, still open on main).** The
   packed `libNacMockVehicle.so` is the stale prebuilt: it contains **0**
   occurrences of the string `NAC_MOCK_EXT_TEMP_RAW`, and every id-405 send
   carries the default `bytes=185` (38/38). Its legacy `VALUES
   ext_temp:18.5C(temp_id405)` label is hard-coded by the old mock and carries no
   raw byte. By the shipped encoding (§`notes/ext-temperature-2026-12-06.md`),
   raw 185 = 525 tenths = **52.5 °C** (group formats 53), *not* 18.5 °C.
   `prepare_rt` does not rebuild this lib (`grep MockVehicle tools/prepare_rt.py`
   → nothing); B18 is the fix.
2. **Master-consumption lines need a wider capture than `tail -20`.** The
   preflight master-log window contained only interposer `NAC_DBUS_CALL` lines.
   Next: full master-log capture (or `NAC_MASTER_PRELOAD`) and grep
   `CExtTemperature|register signal list`.
3. **The status-line pixel stage needs the statusbar-capture run shape**
   (`NAC_RT_STATUSBAR_FRAME` swap frame + shared-layout marker), which the
   media-witness card does not produce. `statusline_acceptance.py` is
   fail-closed by design and refuses to measure ordinary tile frames.

## 4. Next discriminating run

Same card + a rebuilt mock-vehicle (B18) so `NAC_MOCK_EXT_TEMP_RAW=117` reaches
the wire (`NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185`), plus a full
master-log capture; read with
`python3 tools/ext_temperature_readout.py --check <run>` and
`python3 tools/statusline_acceptance.py --require temperature <run>` (the latter
only in a statusbar-capture run).

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

## 5. Replication (second dispatch, 2026-12-09) — owned 2/2

A later dispatch found this lane already merged (`ad8d4b7f`) and re-ran the
identical card once for a second sample (slot 8, same worktree, same image
sha256 `ac6f1a11…3274fca`, `SIX_EVIDENCE=/tmp/w5/ext9b-8b`, `SIX_BOOT_RETRIES=0`).
Bounded artifacts: `runB-replication/` in the evidence dir. Nothing above is
changed; this is only a confirmation.

- `NAC_MASTER_START attempt=1` l.656 → `NAC_MASTER_WAIT owned=1 wait=11s
  attempt=1` l.703 ⇒ **owned 2/2** in this lane under `NAC_PROFILE_DET=1`
  (run9A stock-stub control was 0/4); no B8 stall, no retry invocation.
- fixture below the start: `NAC_PCL_SEED_READ … hex=01` l.485,
  `NAC_EXT_TEMP_AVAIL_SEED … value=01` l.500.
- post-start `registerFor` l.678 → `REGISTER peer=1 on=1 n=18 total=18
  ids=571,…,405,…` l.680 (a later connection l.1578 carries only
  `getDrivingState` — the rejected SensorPrivate handshake).
- `NAC_MOCK_VEHICLE_SEND … id=405 … bytes=185` repeats; `SENSOR_RENAME_ARMED`
  absent (count 0).
- B13 `nac-profile-mock.log` exported, byte-identical (sha256 `bc5c2395…`),
  `det_ready=1 det_register=3 det_notify_op1=3 det_notify_op2=3 skipped=0`.
- media-open frame sha256 `01bfe8eb…` identical to the first run (deterministic).
- `ext_temperature_readout.py` → `status fixture-but-not-available`;
  `statusline_acceptance.py --require temperature` → `NO_CLAIM (blocked at
  master_consumption)`.

No new verdict: registration proven, value path no-claim, as in §2.
