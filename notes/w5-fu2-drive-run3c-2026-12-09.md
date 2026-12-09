# L4 drive run3c (post-B20/B22) — OBC chain verified-zero

**Date:** 2026-12-09 · **Agent:** fleet subagent `w5-fu2-l4c` · **Branch:**
`zeron/w5-fu2-l4c` · **Base:** `origin/main` `a13bf16c` · **Worktree:**
`/private/tmp/nac-w5/fu2-l4c` · **Slot:** 8 · **Run dir:** `/tmp/w5/drive-r3-8`
· **Image:** `emulator-rt/images/rt.cpio.gz` sha256
`d173ba1ff2b34e985584f7a32803654de105a1e889ee8c70a90959b82cbd2fdc` (49,791,605 B,
fresh `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` in this worktree).

**Safety:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. QEMU through `tools/qemu_gate.sh` only
(`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8`), `snapshot=on`, no firmware/NAND/eMMC/
SWL bytes written or edited. The gate released slot 8 at exit; no QEMU left.

## Why this run

Run3b's `CObcLogic::` grep was invalid because `drive.log` was never exported
(B20). B20 is on main (`0588f04f`); this run rebuilds and reruns the exact L4
line from `notes/b20-finish-tile-2026-12-09.md` §"L4 rerun line" with
`$SLOT=8` and `NAC_PROFILE_DET=1` (post-B8 switch; L4 does not judge HOME, so no
SSW chain).

## Command (exactly as run, from the lane worktree)

```sh
EV=/tmp/w5/drive-r3-8
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SMP=1 NAC_RT_TCG_THREAD=multi NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_RT_CRASH_PRELOAD=1 NAC_RT_STATUSLINE_FORCE=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_APP_SERVICES=1 NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app NAC_RT_DLT=1 NAC_RT_VEHICLE_KIND=ice NAC_RT_EV_ENABLED=0 NAC_MOCK_VEHICLE_POWERTRAIN=ice NAC_MOCK_VEHICLE_DEFAULT=1 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_SIGNALS='368=252.33,404=0,755=110.214.6,812=124.1,813=0,752=30,487=62,473=1,346=0.0,744=0,806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0' SIX_TILES=drive SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_APP_WAIT=300 SIX_HOME_WAIT=45 SIX_DEADLINE=1800 SIX_DUMP_WAIT=120 SIX_DUMP_RETRY_WAIT=60 SIX_EVIDENCE="$EV" NAC_PROFILE_DET=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

(The signals value is quoted; the name is not. B20 repeated the quoting trap
finding in run3b; not repeated here.)

## Results

| marker | value | reading |
|---|---|---|
| master | `NAC_MASTER_WAIT owned=1 wait=25s attempt=1 pid=1132` | owned boot |
| drive app | `NAC_TILE_APP_LAUNCH tile=drive pid=3102 port=6261` | launched |
| open frame | `pixels=23428`, `connected_frame=True`, `stream_connected=True` | drive stream rendered (same count as run3b) |
| `open` flag | `False` (`bridge_loaded=false gl_swap=false`) | no-claim only: the stage-2 dump that reads those markers raised (B23) |
| drive app exit | `NAC_TILE_APP_EXIT tile=drive rc=139 secs=60` | **SIGSEGV at 60 s** |
| content region | **0 nonblack px** (x=360..1560, y=120..600, measured on `zz-final.png` with `drive_content_readout._measure_region`) | no values rendered |
| `requestShow DRIVE_3515SkinLogic` | **0** (7 requestShow lines total, none DRIVE_3515) | U3 still open |
| `CObcLogic::` | **0** | see verdict |
| OBC chain markers | all nine 0 (`obc_notify, obc_gate, conso_odb, conso_inst, conso_traj, auton_odb, autonomie, vit_moy, dist_trajet`) | no notify, no refusal |
| `newSignalNotification` / `SensorFrameworkService` lines | 0 in drive.log, 0 in the whole console | fork stays open |
| sensor client activity (drive.log) | registerFor 23, setSignals 23, getSignals 1, getDrivingState 1 | registered and talking |
| crashes | 1 (Drive app rc=139); no backtrace captured |

### Capture verification (the B20 point)

`guest-artifacts.json` `app_logs.files["drive.log"]`: `status=exported`,
`bytes=15718`, `truncated=false`, `sha256=9712b315d36e5d17beeb604ab09eccf4cafabb7aa53954e60fee4809f1f3e2c4`;
the on-disk file re-hashes to the same value; group `app` `matches=1`
`globs=/tmp/nac-tile-apps/drive.log`. Positive control that the app's own
stdout/stderr lands in this file: `SettingsSharedMemory::getExtTemperatureConfig
: 0` (only other non-plumbing line is `Segmentation fault`).

## Verdict

**OBC chain: verified-zero (capture verified, not observed).** With drive.log
exported, sha-verified and non-truncated, `CObcLogic::` is 0 over the app's
whole 60 s life - neither a notify nor the `STATE_OBC_PRESENT` refusal printed.
Per `notes/re/drive-content-2026-12-07.md` §4/§5-B, zero lines with the app log
captured decides the U2 fork toward **the notification never reached
`CObcLogic`**; the next discriminator is the app's `newSignalNotification`
connect / OBC business-app subscription, not the payload grammar.

Two bounds on that zero, labelled:

1. **Lifetime:** the app died with SIGSEGV at 60 s (`rc=139`), so the zero
   covers 60 s only. A crash lane is needed; the crash handler was armed in
   `DriveApplicatio` (`NAC_RT_CRASH_HANDLER_ARMED`) but no backtrace surfaced
   in drive.log or the console.
2. **Sink:** drive.log is stderr/stdout. DLT is a separate sink and was not
   exported (`nac-hmi-dlt.log` is 42 B), so a DLT-only `CObcLogic` line
   cannot be excluded yet.

Supporting facts for the connect/instance fork: the sensor client is
connected (23 answered `registerFor` calls, mock `REGISTER peer=1 on=1`), the
shipped connect-error string ` Error: Cannot connect to newSignalNotification`
did **not** print, and the mock's sent ids are the configured ones (368, 404,
755, …) - the ODB list ids are still unknown (U1), so "no ODB payload was ever
sent" is not excluded either. `NAC_MASTER_MOCK_DEAD/RESTART_FAILED
name=com.contiautomotive.sensor` is guard bookkeeping, not an instance fork:
pid 632 was alive (`NAC_MOCK_VEHICLE_ALREADY_RUNNING pid=632`) and kept serving.

**Next discriminator:** (1) fix B23 below; (2) watch the sensor peer bus
(`/tmp/nac-sensor-bus`) for `newSignalNotification` and correlate it with the
`registerFor` id lists; (3) export the Drive app's DLT; (4) a crash lane for
the 60 s SIGSEGV. `STATE_OBC_PRESENT` remains the gate if any notify appears.

## New harness bug B23 (B20×B22 name collision)

`tools/six_tile_witness.py` on `a13bf16c` defines
`app_log_dump_command` **twice**: the 1-arg `(tile)` form at :382 (added by B22,
`64a4d87b`) and the 2-arg `(mode, tiles)` form at :565 (added by B20,
`0588f04f`). Python keeps the last definition, so the B22 stage-2 call sites
`:1566`/`:1616` raise
`TypeError("app_log_dump_command() missing 1 required positional argument: 'tiles'")`.
This run hit it right after the first drive frame; the witness ended
`tag=exception`. The finish dump (`:850`, correct 2-arg call) still exported
drive.log, so the OBC reading above stands, but `SIX_MARK_*`, the stage-3 HOME
path and the frame record in summary.json never ran. Fix: rename one function
(e.g. the B22 one to `app_log_probe_command`) + a test that calls both.
`tests/test_app_log_finish_tile.py` (6 OK here) covers the 2-arg function only.

## Evidence

`evidence/wave5-drive-run3c-2026-12-09/`: `app-logs/drive.log`,
`app-logs/nac-combined-hmi.log`, `guest-artifacts.json`, `summary.json`,
`zz-final.png`, `console-exception.log`, `console-exception-end.log`,
`driver-console.log`, `app-log-readout.txt`, `drive-content-readout.txt`.
Raw run dir `/tmp/w5/drive-r3-8` (ephemeral; PPMs and the 9.7 MB dir are not
committed). The readout commands and their verbatim output are in
`drive-content-readout.txt`; note the tool's own `--evidence` invocation
returns no-claim (`console-exception*.log` is not a name it globs) and its
verdict path stops at `no-frame` (summary frame null, B23) - the 0-px region
number is the separately-labelled measurement above.
