# Wave-5 climate L8 variant (b) on slot 8 (2026-12-09) — **NO-CLAIM**

**Verdict: NO-CLAIM for climate ownership / frame.** The boot itself was healthy
(the HMI master owned `org.ovip.uifwk`, so this is **not** a B8 no-claim), but
the launched variant never started `ClimateApplication`: the LUC pre-land save
did not confirm and the launcher skipped the app. There is therefore **no
ownership attempt, no climate frame and no crash** to read. The run does give a
positive mechanism observation for **U1**: the unseeded persistence store blocks
the climate launch gate (see §5).

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
Nothing here is a G4 result.

## 1. Provenance

| item | value |
|---|---|
| date | 2026-12-09, run window 12:56–13:01 local (dir mtimes) |
| host | owner Mac (24 GiB / 10 cores), one boot through `tools/qemu_gate.sh` |
| slot | **8** (`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8`); gate printed `acquired slot 8`; other lanes held slots 6/7/9 while this run was live (observed lock dirs, untouched) |
| guest | `NAC_RT_SMP=1`, `NAC_RT_MEM=1G`, `NAC_RT_STREAM_PARK=0` |
| worktree | `/private/tmp/nac-w5/climate-b`, branch `zeron/w5-climate-b` from `origin/main` `891a514b` |
| harness commit | **`5b6619b1`** — climate witness seed-defaults fix (§2), on top of `891a514b` |
| payload | `emulator-rt/images/rt.cpio.gz` sha256 `6ba0308c01a6b5eb5e73894bc387d63cc2acf8570fa5a6090a13fa368ea19d3b`, built once in this worktree with `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` |
| boot card | `firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img` sha256 `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d` (`snapshot=on`, read-only) |
| exit status | **1** (`exit-status.txt`) — witness `CLIMATE RUNNER_RC 1` after its 900 s budget |

Command (verbatim; `READY.txt`):

```sh
NAC_PROFILE_DET=1 NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 NAC_RT_SMP=1 \
NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 \
NAC_RT_SEED_RCT=0 NAC_RT_SEED_RCT_FACTORY=0 NAC_RT_PCL_FIXTURE=0 \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out /tmp/w5/climate-b-8 --secs 900 \
  --luc-unit ovip-sys-veh-climate --probe-mode none
```

Card adaptations: `--run-dir` was **dropped** (the witness CLI has no such flag;
`tests/test_climate_b8.py` pins that the variants may only pass supported
flags), `--out` is the spawn instruction's `/tmp/w5/climate-b-8`, and
`NAC_PROFILE_DET=1` is prepended per the post-B8-verdict switch.

## 2. Harness fix made before the boot (why the run is meaningful)

`tools/climate_witness.py` sets `NAC_RT_SEED_RCT=1`, `NAC_RT_SEED_RCT_FACTORY=1`
and `NAC_RT_PCL_FIXTURE=1` with `os.environ.update({...})`. That **overwrites** a
caller's `=0`, and `hmi-start.sh` reads the values from the guest entry line, so
the card's variant (b) would have measured the **seeded** store while claiming
the unseeded one (the ext-temp run7/8 inert-knob class). Commit `5b6619b1`
restores caller-provided values after the defaults block; unset keeps the
documented defaults. The entry line proves the fix worked in this run
(`entry-seed-env.txt`): `NAC_RT_SEED_RCT=0 NAC_RT_SEED_RCT_FACTORY=0
NAC_RT_PCL_FIXTURE=0` (37 keys, 827 B inline, under the 1015 B cap).

Offline tests in this worktree: 96/97 pass; the one failure
(`test_climate_entry_budget.test_r3_switch_rides_the_inline_line`) is
**pre-existing on main `891a514b`** (reproduced in the lead's tree), not from
this change.

## 3. What happened

- **Master: healthy, not B8.** `NAC_MASTER_START attempt=1` →
  `NAC_MASTER_WAIT owned=1 wait=12s attempt=1 pid=1081 lived=0
  comm=UIFwkMasterProc`; **no** `NAC_MASTER_RETRY`, **no**
  `NAC_MASTER_START_FAILED`. `tools/climate_b8.py` reports `boot=owned`.
- **Carousel reached**: `NAC_RT_COMBINED_CAROUSEL_READY`.
- **Climate launcher**: `NAC_TILE_START_BEGIN tile=climate mode=start` →
  `NAC_TILE_PRE_MASTER_WAIT tile=climate wait=0s owned=1` →
  **`NAC_TILE_LUC_ARM tile=climate unit=ovip-sys-veh-climate.service
  state=unconfirmed`** → **`NAC_TILE_APP_LAUNCH_SKIPPED tile=climate
  reason=preland_save_unconfirmed`** → `NAC_TILE_START_RC tile=climate rc=4`.
- **No app process**: no `NAC_TILE_APP_LAUNCH tile=climate`,
  no `NAC_TILE_CLIMATE_REPORT`, no `NAC_TILE_CLIMATE_OWNER*`.
- **Witness** waited its full budget and timed out:
  `CLIMATE SERVICE tag=timeout … owned_expected=None owned_alias=None`,
  `CLIMATE SNAPSHOT timeout nonblack=0 size=0x0`,
  `CLIMATE FRAME_RULE tag=timeout accepted=0 reason=no climate stream frame
  was captured`, `CLIMATE TIMEOUT`, `CLIMATE RUNNER_RC 1`.

The launch gate (`luc_context_arm`, `emulator-rt/guest/nac-tile-apps.sh:276`)
only arms on a **new** `CKey::save(QString: ovip-sys-veh-climate.service ):
TRUE` line in the guest DLT log. That line lives in the guest DLT log, which
this witness does not export, so its absence is an **inference** from the
launcher verdict, not an observed line (§5).

## 4. Card accept markers

| marker | result |
|---|---|
| `NAC_MASTER_WAIT owned=1` | **PRESENT** (`owned=1 wait=12s attempt=1`) |
| `NAC_TILE_START_BEGIN tile=climate` | **PRESENT** |
| `NAC_TILE_APP_LAUNCH tile=climate pid=…` | **ABSENT** (launch skipped) |
| `NAC_MOCK_VEHICLE_REGISTER … n=24 ids=…` | **ABSENT** — only the status-line client registered (`n=18 ids=571,…,668`); no climate 24-id call |
| `NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateService owned=1` + `…_OWNER_PID` | **ABSENT** (never attempted) |
| app lines `Interface found` / `accessGranted` / `invoking method createAdaptor` / `Service was registered over systemBus` / `DBus service config OK` | **ABSENT** (all 0) |
| `CLIMATE R2` with real min/max/step | **UNREAD** (`frontLeftTemperature not in this console`) |
| `CLIMATE R3 registration_n=24 bound=…` | `registration_n=18 bound=none` (status-line set only) |
| climate frame ≠ hmi frame, >4000 px, `CLIMATE FRAME_RULE accepted=1` | **NO FRAME** (`accepted=0`, `size=0x0`) |

Readout split: `CLIMATE_G4_R1 split=no_app_trace owned=None alias_owned=None`
(G0 class: the launcher never ran the app). None of G2/G3/G6 applies.

Crashes: **0** crash lines; the app never started.

Guest artifacts: `guest-artifacts.json` / `guest-logs/` are **ABSENT by
construction** in this lane (B13's export is wired into `six_tile_witness.py`
only); see `guest-artifacts-ABSENT.txt`. The console report is the substitute
channel and it never ran.

## 5. Persistence store contents (the U1 reading)

| observation | value | source |
|---|---|---|
| entry env | `NAC_RT_SEED_RCT=0 NAC_RT_SEED_RCT_FACTORY=0 NAC_RT_PCL_FIXTURE=0`, `NAC_PROFILE_DET=1` | `entry-seed-env.txt` |
| pre-master RCT seed line `NAC_RCT_SEED` | **absent** (0) | `absence-checks.txt` |
| PCL fixture | `NAC_PCL_FIXTURE_SKIPPED` | `absence-checks.txt` |
| persistence daemons | `NAC_RT_PERSIST_START persadm` / `perscache` present | console |
| LUC pre-land save | **unconfirmed** → launch skipped | launcher markers |

**Cross-lane context (not this lane's evidence):** the two contemporaneous
seeded sibling climate boots on slots 7/9 (`/tmp/w5/climate-a-7`,
`/tmp/w5/climate-c-9`) show `NAC_TILE_LUC_ARM … state=armed` and carry
`NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1` in their entry
lines. This run is the only one with `=0`, and the only one with
`state=unconfirmed`. Same launcher, same witness family.

Reading: the unseeded store is **on the critical path before the climate app
starts** (the HMI session-state save cannot confirm), so U1 is implicated at
the **launch gate**, not at the ownership gate (which was never reached). The
causal step `save != TRUE` is inferred from the launcher verdict plus the
seed A/B; the DLT line itself was not captured.

## 6. Next discriminators (in order)

1. **Observe the save line**: export the guest DLT log (`/tmp/nac-dlt-receive.log`)
   B13-style (or add the bounded `CKey::save` grep to `climate_report`) and read
   `CKey::save(QString: ovip-sys-veh-climate.service ): TRUE|FALSE` per preland
   attempt. Turns §5's inference into a line.
2. **Separate launch gate from ownership**: rerun variant (b) with
   `NAC_TILE_PRELAND_REQUIRE=0` so the app launches despite the unconfirmed
   save, then read ownership/frame. **Caveat:** that knob is read in the guest
   but is **not** in `tools/qemu_rt3.py`'s forwarding list today (checked: 0
   hits), so it must be added to the forward list first or the run is inert.
3. **Witness efficiency**: `climate_witness.py` does not abort on
   `NAC_TILE_START_RC != 0`; it burned the full 900 s after the launcher had
   already exited rc=4. Abort on the RC marker (or on `NAC_TILE_APP_LAUNCH_SKIPPED`)
   and snapshot there.

## 7. Cleanup

QEMU exited with the witness; the slot-8 gate lock is released
(`/tmp/nac-qemu-gate.lock.slot8` gone). Other lanes on slots 6/7/9 were left
running and untouched. No retry was made (one boot per the spawn instruction).

## 8. Files

`READY.txt`, `exit-status.txt`, `host-stdout.log` (witness stdout/stderr),
`console-exit.log` (full console, 7 641 lines), `markers-timeout.txt`,
`climate-readout-timeout.txt`, `climate-service-timeout.txt`,
`climate-clhm-timeout.txt`, `climate-report-timeout.txt`,
`received-signal-timeout.txt`, `sensor-register-timeout.txt`,
`dbus-calls-timeout.txt`, `readout-b8-cli.txt`, `readout-g4-cli.txt`,
`entry-seed-env.txt`, `launch-skip-context.txt`, `absence-checks.txt`,
`guest-artifacts-ABSENT.txt`, `qemu-run-dir/qemu-stderr.log`. `SHA256SUMS`
covers every file except itself.
