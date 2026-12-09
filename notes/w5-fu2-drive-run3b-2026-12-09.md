# L4 drive run3b (slot 7) — B19 full app-log rerun: NO-CLAIM (app log still not captured for the Drive tile)

**Date:** 2026-12-09 · **Lane:** w5-fu2-l4 · **Worktree:** `/private/tmp/nac-w5/fu2-l4`
· **Branch:** `zeron/w5-fu2-l4` from `origin/main` `86134135`.
**Mode:** one gated QEMU run (slot 7) after one `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`
build in this worktree. **No firmware/NAND/eMMC/SWL bytes touched.**
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. This is a no-claim, not a content verdict.

## Build and run

* Image: `emulator-rt/images/rt.cpio.gz` sha256
  `da392d4bd1398dbdf902bec3aeff7e0374fac717fd7bf9f4832fabeed5189ab2`
  (49,791,155 B).
* Gated line: the L4 card (`notes/wave5-content-lanes-2026-12-09.md` §1 L4)
  as given in `notes/app-log-export-2026-12-09.md` with `$SLOT=7`,
  `SIX_EVIDENCE=/tmp/w5/drive-r3-7`, `SIX_DUMP_WAIT=120`,
  `SIX_DUMP_RETRY_WAIT=60`, post-B8 switch `NAC_PROFILE_DET=1`
  (L4 does not judge HOME → no SSW chain).
* **Harness quoting defect (labelled, not a verdict):** the card quotes the
  whole token `'NAC_MOCK_VEHICLE_SIGNALS=…'`. In zsh that is a command word,
  not an assignment → `zsh: command not found` / `RUN_RC=127` **before QEMU
  started** (no gate slot taken, no lock). Relaunched with only the value
  quoted (`NAC_MOCK_VEHICLE_SIGNALS='368=252.33,…'`). The run below is that
  relaunch. (Different from the earlier cl-a entry-line length cap,
  `84e4fe75`.)
* Run facts: `qemu-gate: acquired slot 7`; QEMU pid 44882;
  `SIX RUN SUMMARY … boot_time_s=117.1 master_owned=True … app_launch=True
  slt_alive=False swap=True stream_connected=True pixels=23428 … open=True
  home=False`; `SIX DONE pass=False`, witness exit 1.
  `NAC_MASTER_WAIT owned=1 wait=13s attempt=1 pid=1116` (no stall).

## Markers (from `/tmp/w5/drive-r3-7`, committed under `evidence/wave5-drive-run3b-2026-12-09/`)

| item | value |
|---|---|
| master | `owned=1 wait=13s attempt=1` |
| Drive app open | `open=True pixels=23428` frame sha256 `c3e98f14…` (frame-wide nonblack 359,319) |
| HOME | `home=False home_proof=fail-closed` (`base=1 after=1`) — **out of scope for L4**, no SSW in this card |
| sensor registers | 54 `NAC_MOCK_VEHICLE_REGISTER` lines; `post_launch_registers=23` (readout); 17 `NAC_MOCK_VEHICLE_EXTRA` overrides. The `ids=` lists are still truncated in the console (`…,549,...`) — U1 of the run note stays open |
| OBC notification chain | `obc_notify:0 obc_gate:0 conso_odb:0 conso_inst:0 conso_traj:0 auton_odb:0 autonomie:0 vit_moy:0 dist_trajet:0` |
| content region | **0** nonblack px (x=360..1560, y=120..600), threshold 200 → `no-content` |
| `requestShow name=DRIVE_3515SkinLogic` | **0** (combined-hmi and master exported logs) — U3 still open |
| `CObcLogic::` call sites | **none captured** — see below |
| `newSignalNotification` / `SensorFrameworkService` lines | **none captured** (same reason) |
| crashes | **0** (the one grep hit is a quoted shell fragment in the `hmi_log_sigs` command line plus a carinfo signal line) |
| det arm | `NAC_PROFILE_DET=1` passed; arm-live markers not surfaced in the console (stub stderr goes to guest `/tmp/nac-profile-mock.log`, exported `absent`). Master owned regardless |

## Why the CObcLogic fork is still undecided (a B19 tile-argument gap)

The B19 export ran, but for the **wrong tile name**:

```
SIX_APP_LOG_GROUP group=app matches=0 globs=/tmp/nac-tile-apps/apps.log
SIX_APP_LOG_GROUP group=hmi matches=16 globs=/tmp/nac-hmi-*.log,/tmp/nac-combined-hmi.log
SIX_APP_LOG_GROUP group=nav matches=0 …
SIX_APP_LOG_GROUP group=watch matches=1 …
```

The Drive app log is `/tmp/nac-tile-apps/drive.log` (the per-tile
`$work/$tile.log`; the same file the `SIX_LOG_drive` window tails). It was not
exported because `six_tile_witness.finish()` sends
`sh /tmp/nac/nac-evidence.sh finish <current() or 'apps'>`
(`tools/six_tile_witness.py:759-771`) and `current()` is `None` once the
single-tile loop has advanced. So `app_logs_block apps` globbed `apps.log`,
which does not exist here. Grepping every exported app log for `CObcLogic::`
gives 0, but **without drive.log that 0 is not a negative**:
`never-called` vs `not-captured` (U2) remains exactly as undecided as after
cl-a. The console's `SIX_LOG_drive` window also carries no `CObcLogic::`
line (bridge/GL/D-Bus lines only), which is equally non-decisive.

`python3 tools/drive_content_readout.py --evidence /tmp/w5/drive-r3-7`:
`DRIVE CONTENT verdict=no-content reason=content region 0 < threshold 200`;
`ACCEPT region_nonblack=0 threshold=200 obc=none`.

## Verdict

**NO-CLAIM.** Content region 0 px, all nine OBC chain markers 0, no
`requestShow DRIVE_3515`, and the Drive app log was not exported → the
`CObcLogic` question cannot be decided from this run.

## Next discriminator

1. Fix the finish-dump tile argument in `six_tile_witness.finish()` (pass the
   tile that actually ran, e.g. `SELECTED[0]` / the tile before the index
   advance, or add a `SIX_APP_LOG_TILE` knob), rebuild the guest image, rerun
   the same card line.
2. Then `grep -ac 'CObcLogic::' "$EV/app-logs/drive.log"`:
   * lines > 0 → `STATE_OBC_PRESENT` is the gate (run note §5-A: presence/
     config field first, values as multi-byte lists);
   * 0 **with drive.log captured and sha-verified** → `CObcLogic` never got
     it (run note §5-B: `newSignalNotification` connect /
     `Fail to get instance of SensorFrameworkService`).

No QEMU and no lock left (the empty post-run `.qemu-rt.lock` was confirmed
un-held and removed).
