# Climate G4 r2 (2026-12-08) — B8 master-stall, **NO-CLAIM**

**Verdict: NO-CLAIM.** The climate app was never started in this run. There is
**no app startup, no ownership line and no climate frame** — the run does not
answer the service-ownership vs rendering question, and nothing here is a G4
result. `vehicle_tested=false`, `installable=false`.

## Provenance

| item | value |
|---|---|
| date | 2026-12-08, READY at `2026-12-08T20:18:10Z`, evidence written 21:19 local |
| host | owner Mac (24 GiB / 10 cores), one boot through `tools/qemu_gate.sh` |
| slot | **2** (`NAC_QEMU_SLOTS=10 NAC_QEMU_MAX_HOST_SLOTS=2 NAC_QEMU_SLOT_PREF=2`); gate acquired slot 2; `qemu_others=1` at launch (READY precondition met) |
| guest | `NAC_RT_SMP=1`, `NAC_RT_MEM=1G`, `NAC_RT_STREAM_PARK=0` |
| worktree | `/tmp/nac-g4-wt`, detached from **main `d20f759d`** (2026-12-08); **no build** |
| links | `firmware` → shared checkout (read-only); `emulator-rt/images/rt.cpio.gz` → shared pinned payload (read-only) |
| payload | `emulator-rt/images/rt.cpio.gz` sha256 `34ff324042d6f754e669ffce134b955c70b3feb69f339dc56edb6bd063dd45f6` |
| boot card | `firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img` sha256 `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d` (1 GiB) |
| exit status | **1** (`exit-status.txt`) — witness `CLIMATE RUNNER_RC 1` |

Original command (also verbatim in `READY.txt`):

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_MAX_HOST_SLOTS=2 NAC_QEMU_SLOT_PREF=2 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out /tmp/g4r2-1796761090 --secs 420 \
  --luc-unit ovip-sys-veh-climate --probe-mode none
```

Host stdout is `host-stdout.log` (the witness's own stdout/stderr, 36 lines).

## What happened

The HMI master never owned `org.ovip.uifwk`; the witness aborted early with its
B8 guard, before the carousel and therefore before any climate launch:

- `NAC_MASTER_START attempt=1` → `NAC_MASTER_WAIT owned=0 wait=60s attempt=1`
- `NAC_MASTER_RETRY reason=not_owned attempt=2` → `NAC_MASTER_WAIT owned=0 wait=60s attempt=2`
- `NAC_MASTER_START_FAILED attempts=2`
- `com.ovip.afw.ProfileManagement` and `com.contiautomotive.sensor` mocks were
  reported `MOCK_DEAD` and their restart failed (same B8 family as b4-run2).
- Witness: `CLIMATE MASTER_STALL outcome=no-claim reason=master_never_owned_org.ovip.uifwk`

## Explicit absences (grep counts over `console-exit.log`)

| marker | count |
|---|---|
| `NAC_TILE_START_BEGIN` | 0 |
| `NAC_TILE_APP_LAUNCH tile=climate` | 0 |
| `NAC_TILE_CLIMATE_OWNER` | 0 |
| `NAC_TILE_CLIMATE_REPORT` | 0 |
| `NAC_TILE_APP_SHOW tile=climate` | 0 |
| `NAC_RT_COMBINED_CAROUSEL_READY` | 0 |
| climate frame files (`.ppm`/`.png`) | 0 |

So: **no ownership answer** (`owned=None`, `split=no_app_trace`, not G2/G3/G6),
**no frame** (`FRAME_RULE accepted=0 reason=no climate stream frame was captured`,
`SNAPSHOT nonblack=0 size=0x0`), **no data** (R2 unread; R3 `registration_n=18`
is the status-line client, not the climate 24-id set, `bound=none`).

## Readouts

- `readout-g4-cli.txt` (`tools/climate_g4_readout.py --evidence .`):
  `CLIMATE_G4_READOUT done split=no_app_trace temp_read=0 map_bound=0`
- `readout-b8-cli.txt` (`tools/climate_b8.py --evidence .`):
  `CLIMATE_B8 tag=. boot=stall entry_keys=0 entry_bytes=0` /
  `CLIMATE_B8 tag=._MASTER attempts=2 owned=False start_failed=1`
- `markers-decisive.txt` is a bounded excerpt of the master-stall console
  lines; the full raw console is preserved (`console-exit.log`, 64 531 B).

## Cleanup

The QEMU of this run is gone and the slot-2 gate lock was released. An
unrelated slot-3 lane (QEMU + lock) was live afterwards and was **not**
touched. **No retry was made** (per the run instruction). The worktree
`/tmp/nac-g4-wt` is kept because it holds this evidence.

## Files

`READY.txt`, `host-stdout.log`, `exit-status.txt`, `console-exit.log`,
`console-master-stall.log` (byte-identical to `console-exit.log`),
`markers-master-stall.txt`, `markers-decisive.txt`,
`climate-service-master-stall.txt`, `climate-clhm-master-stall.txt`,
`climate-report-master-stall.txt`, `climate-readout-master-stall.txt`,
`received-signal-master-stall.txt`, `sensor-register-master-stall.txt`,
`dbus-calls-master-stall.txt`, `readout-g4-cli.txt`, `readout-b8-cli.txt`,
`qemu-run-dir/console.log`, `qemu-run-dir/qemu-stderr.log`
(`qemu-system-arm: terminating on signal 15` from the gate's cleanup after the
stall abort). `SHA256SUMS` covers every file in this directory.
