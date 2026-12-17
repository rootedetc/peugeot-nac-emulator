# W88 Slot 6 gated runs — climate control lane + wire 405 (2026-12-17)

Four gated QEMU runs on **slot 6 only**, all through `sh tools/qemu_gate.sh`
with `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=6 NAC_RT_STREAM_PARK=0
NAC_RT_SMP=1 NAC_ASSETS=/Users/marko/Documents/peugeot`, on branch
`rootedetc/w88-vibe-climate-settings` at `9b9cb78f`.

Worktree setup (gitignored, established worktree pattern): `firmware ->
/Users/marko/Documents/peugeot/firmware`, `tools/zig ->
/Users/marko/Documents/peugeot/tools/zig`; guest runtime built in this
worktree with `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` so the packed
`rt.cpio.gz` carries this lane's edited `20-vehicle-status.sh` (verified:
`NAC_MOCK_EXT_TEMP_RAW` present in the packed image).

**Rootfs integrity:** `rootfs-sd.img` SHA-256
`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
before the first run and after every run — identical all four times.
**Snapshot:** every QEMU argv carried `snapshot=on` (observed via pgrep
during attempt 1; the lane never writes the base image).
**Cleanup:** after each run, 0 `qemu-system-arm` processes of this lane and
the slot-6 gate lock released (verified after all four runs).

## Runs

| dir | knob | console facts | verdict |
|---|---|---|---|
| `w88-climate-405-control-2026-12-17-slot6` (attempt 1) | `NAC_MOCK_EXT_TEMP_RAW=117` | `NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185 source=NAC_MOCK_EXT_TEMP_RAW`, then `NAC_MASTER_START_FAILED attempts=2` | `MASTER_STALL no-claim` (B8), rc=1 |
| `...-attempt2` | `=117` | same 405 marker, same master stall | no-claim, rc=1 |
| `...-attempt3` | `=117` | same 405 marker, same master stall | no-claim, rc=1 |
| `...-control-noknob` (control) | unset (helper default) | `NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=185 tenths=525 source=default`, same master stall | no-claim, rc=1 |

Run command (attempts 1–3; the control dropped `NAC_MOCK_EXT_TEMP_RAW=117`
and `--control`):

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=6 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_ASSETS=/Users/marko/Documents/peugeot NAC_MOCK_EXT_TEMP_RAW=117 \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/<dir> --secs 420 --luc-unit ovip-sys-veh-climate \
  --probe-mode none --control LabelToggleButton_QMLTYPE_13=808,671
```

The `--control` point is the A/C-band `LabelToggleButton_QMLTYPE_13` at
stream (808, 671), the point measured in the slot-3 run
(`evidence/climate-g4-rct-2026-12-11-slot3`, recorded in
`tests/test_climate_control.py`); the witness is fail-closed, so a miss
would have been a named no-claim, not a pass.

## What this proves

1. **Wire signal 405 live, through the new explicit forward.** With
   `NAC_MOCK_EXT_TEMP_RAW=117` the helper served id 405 as raw 117 and
   logged `tenths=185` — the shipped `CExtTemperature` conversion
   `(raw - 80) * 5` — with `source=NAC_MOCK_EXT_TEMP_RAW`. The knob reached
   the helper through the explicit launch-list forward added in
   `20-vehicle-status.sh` (both copies) in `ce91a779`.
2. **The empty-forward label fix is live-honest.** The control run (knob
   unset, hook forwards `""`) logged `source=default` with raw 185 —
   exactly the pre-change behaviour, verified by the `9b9cb78f` ctor fix.
3. **The B8 master stall is independent of the 405 knob.** All four boots
   (three with raw=117, one control with the default raw=185) stalled at
   `NAC_MASTER_START_FAILED attempts=2` — the master never owned
   `org.ovip.uifwk`, so the ClimateApplication never launched and the
   interactive-control click was never attempted. This is the pre-existing,
   board-tracked B8 stall (cf. `tools/climate_run.sh` retry policy), not a
   regression from this lane; host contention (three other lanes' QEMUs
   were running concurrently) may have raised its rate today.

## What this does NOT prove

- No climate frame, no control delivery, no state delta: the app never
  started (master stall). G4 interactive controls remain **unverified
  live**; the offline control path (delivery attestation, repaint, and the
  new setSignals state-delta observation) is unit-tested only.
- Master-side consumption of id 405 (`CExtTemperature` → status line) was
  not re-observed this session (master stalled before HMI start).
- No Settings tour or B9 live run this session (slot/time budget spent on
  the climate lane; the tour runs through `six_tile_witness.py`, which is
  another lane's ownership).

`vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No firmware/NAND/eMMC/SWL writes; the base
rootfs hash is unchanged across all runs.
