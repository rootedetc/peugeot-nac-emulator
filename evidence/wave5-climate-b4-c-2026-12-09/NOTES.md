# Wave-5 L8 climate variant (c) — slot 9, one gated boot (2026-12-09)

**Lane:** `zeron/w5-climate-c` · worktree `/private/tmp/nac-w5/climate-c`
(the card's `/private/tmp/nac-w5/cl-c` is another live lane's worktree).
**Base:** `origin/main` `891a514b`.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No frame was captured; nothing here is a
climate-content claim.

## Command (exact)

```sh
cd /private/tmp/nac-w5/climate-c && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=9 \
  NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 \
  NAC_PROFILE_DET=1 NAC_MOCK_VEHICLE_SENSOR_RENAME=1 NAC_MOCK_VEHICLE_VERBOSE=1 \
  sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
    --out /tmp/w5/climate-c-9 --secs 900 --luc-unit ovip-sys-veh-climate \
    --probe-mode none
```

Card deviations (labelled, not silent):

* `--run-dir` from the L8 card is **not accepted** by `climate_witness.py` on
  this revision (`argparse: unrecognized arguments`, exit 2, no QEMU). It was
  dropped; the witness derives its own short run dir
  `/tmp/nac-climate-climate-c-9`.
* `NAC_MOCK_VEHICLE_VERBOSE=1` is overridden to `0` by the witness itself
  (`tools/climate_witness.py:595`), so the card's value is inert in this lane.
* The run used `NAC_PROFILE_DET=1` (post-B8 switch) and no SSW chain, as
  instructed for this variant.

## Build

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` in the lane worktree:

* `emulator-rt/images/rt.cpio.gz` sha256
  `d1c0279beaae2371b5ff9c42860e58bffdd00a2d17a495e6f4f6b00233eac477`
* `emulator-rt/images/rt-stock.cpio.gz` sha256
  `ba5526febfbb64a31b8730382a426a170e0f30cc4f86d31915ad2647defa8cce`

## Verdict

| item | result |
|---|---|
| master ownership | **owned=1** (`NAC_MASTER_WAIT owned=1 wait=12s attempt=1 pid=1329`, console-exit l.660) — no B8 stall |
| det stub | arm-live `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1` (l.492, l.551) |
| **variant (c)** | **INERT** — `NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED` count 0, `..._INVALID` count 0, `..._PEER_RELISTEN_ARMED` count 0 |
| sensor plane | live: master `NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=18 total=18 ids=571,572,573,574,575,576,577,405,734,735,736,737,738,739,740,474,555,668` (l.632-633, **after** `NAC_MASTER_START` l.613); `NAC_MOCK_VEHICLE_SET` calls 1..13 (6+6+4+2+2 then periodic clock sets) |
| climate ownership | `owned=0` for `com.ovip.hmi.ClimateService` and for the alias `...ClimateHMIService` (l.1432-1433, repeated per show attempt) |
| climate app | `NAC_TILE_APP_LAUNCH tile=climate pid=3199` (l.1175) → `NAC_TILE_APP_EXIT tile=climate rc=127 secs=0` (l.1177) → `NAC_TILE_APP_DIED tile=climate bus=com.ovip.hmi.ClimateService` (l.1189); process state `Z (zombie)` |
| CLHM ownership steps | none (`climate-clhm-timeout.txt` is empty) |
| frame pixels | **none** — `CLIMATE SNAPSHOT timeout nonblack=0 size=0x0`, `CLIMATE FRAME_RULE accepted=0 reason=no climate stream frame was captured` |
| crashes | none (`CRASH|SIGSEGV|SIGABRT` count 0); QEMU stderr is only `terminating on signal 15` at the witness timeout |

**Verdict: no-claim for climate content.** Variant (c) measured nothing
because it is inert.

## Why (c) is inert

Two facts, each read from the run, not inferred:

1. The knob **did reach the guest**: `NAC_DIAG_EXPORT_OK_NAC_MOCK_VEHICLE_SENSOR_RENAME=1`
   (l.397), and the packed `/tmp/nac/services.d/20-vehicle-status.sh` is the
   RT-lane copy that forwards it (line 52; extracted from this run's
   `rt.cpio.gz`). This lane does **not** use the stock-overlay copy.
2. The helper binary cannot act on it: the packed
   `/tmp/nac/libNacMockVehicle.so` (committed, sha256
   `81a6a32ad33f3898bb5f0ec12a5323832414496f73d577289fb088effc76616c`) has
   **zero** `SENSOR_RENAME` strings, while the source
   `emulator-rt/guest-src/nac_mock_vehicle.c:1794` does implement the knob.
   `tools/prepare_rt.py` does not build this helper
   (`emulator-rt/guest-src/build_mock_vehicle.sh` is a separate manual step),
   so the image always packs the stale committed `.so`.

So the card's stock-overlay hypothesis (open question 5) is **not** the cause
here; the env plumbing is correct. The cause is the un-rebuilt mock helper.

## Why the climate app never starts (separate lane defect)

`climate_witness.py:551` sets `NAC_RT_FAKE_UNITS=1`. In
`emulator-rt/guest/nac-tile-apps.sh` the app launch is
`/bin/busybox env -i … LD_PRELOAD=<libNacStreamBridge.so> $cli "$bin" …`
with `$cli=/tmp/nac/nac-fake-unit.sh ovip-sys-veh-climate.service`. The wrapper
is a POSIX shell script, so the bridge is preloaded into **busybox sh**, which
does not provide `pthread_create` (glibc 2.18 keeps it in libpthread.so.0).
The app log shows exactly `/bin/sh: symbol lookup error:
/tmp/nac/libNacStreamBridge.so: undefined symbol: pthread_create`, and the app
exits 127 in 0 s before exec. The same line is in the concurrent slot-7
climate-a run and in the older `evidence/ext-temperature-2026-12-07/run6`.

## Next discriminators

1. Rebuild the mock (`sh emulator-rt/guest-src/build_mock_vehicle.sh`), repack,
   and rerun (c): `SENSOR_RENAME_ARMED` becomes possible and the rename probe is
   then actually measured.
2. Fix the climate launch so the bridge preload applies only to the app exec
   (e.g. the wrapper saves/unsets `LD_PRELOAD` for the shell and re-execs the app
   with it), or preload libpthread as well; then rerun for ownership/content.
   A `NAC_RT_FAKE_UNITS=0` boot is the cheap discriminator, with the caveat that
   PCL cgroup unit resolution changes too.

## Files

`console-exit.log` (sha256 `9df8856280332baf2884e5a69a51ca809a3fe8818e340e9d73d7635e290245e5`),
`markers-timeout.txt`, `climate-report-timeout.txt`,
`climate-service-timeout.txt`, `climate-clhm-timeout.txt`,
`sensor-register-timeout.txt`, `climate-readout-timeout.txt`,
`received-signal-timeout.txt`, `dbus-calls-timeout.txt`, `run.log`,
`qemu-stderr.log`.

`guest-artifacts.json` / `guest-logs/` are **absent by construction**:
B13's export is wired into `six_tile_witness.py`, not `climate_witness.py`.
Nothing was fabricated in their place.
