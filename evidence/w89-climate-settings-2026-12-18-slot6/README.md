# W89 Slot 6 gated runs — live climate G4 control attempt, wire 405, B8 master-stall A/B, Settings tour/B9 (2026-12-18)

All runs on **slot 6 only**, through `sh tools/qemu_gate.sh` (or the tour
witness's own gated child) with `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=6
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_ASSETS=/Users/marko/Documents/peugeot`,
on branch `rootedetc/w89-climate-settings-live` at `b92d1bb4` (dev).

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No firmware/NAND/eMMC/SWL writes; no shipped
QML/binary bytes edited; no host-drawn UI; no `git push`.

**Rootfs integrity:** `rootfs-sd.img` SHA-256
`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
verified before the first run and after every run — identical every time.
**Snapshot:** every QEMU argv observed with `snapshot=on` (pgrep during runs).
**Cleanup:** after each run, 0 lane QEMU processes and the slot-6 gate lock
released (verified after runs 1, 2, 3 and tour 1).

Worktree setup (gitignored): `firmware -> /Users/marko/Documents/peugeot/firmware`,
`tools/zig -> /Users/marko/Documents/peugeot/tools/zig`; guest runtime built
in-worktree with `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`. The packed
`rt.cpio.gz` was verified to carry (a) the explicit `NAC_MOCK_EXT_TEMP_RAW`
forward in `nac/services.d/20-vehicle-status.sh` and (b) a `libNacProfileMock.so`
rebuilt from current source **with** the `NAC_PROFILE_DET` branch (the tracked
HEAD binary predates it; `prepare_rt` rebuilds this lib on every run —
`always=True` entry — so the treatment arm is not inert).

## The B8 master-stall A/B (the lane's main finding)

`NAC_MASTER_START_FAILED` is the B8 one-shot gate (pinned in
`notes/re/b8-master-startup-pin-2026-12-06.md`): the master registers
`org.ovip.uifwk` only when `notifyHMIMasterInitialized` sees `[0xf5]`
(profile `notifyClient` op=1 with the master's own client id) **and** `[0xf6]`
(NSM `GetSessionState` replies with `NsmErrorStatus==1`) in the same process,
with no retry. The stock single-client profile stub decides the op=1 pair on
its own mock-start timer, sends **one pair ever**, and keeps a single shared
`client_id` buffer (`notes/b8-det-2026-12-08.md` D1–D4). `NAC_PROFILE_DET=1`
(existing opt-in knob, verbatim-forwarded) anchors the pair to each
`registerMe`, exactly once per registration (D5).

| arm | runs | result |
|---|---|---|
| control (knob unset) | r1 here + 4 W88 runs | **5/5 stalled** at `NAC_MASTER_START_FAILED attempts=2` — including r1 under low host contention (2 other lanes), so the stall is the gate, not load |
| treatment (`NAC_PROFILE_DET=1`) | r2, r3, tour 1, tour 2 | **4/4 owned** `org.ovip.uifwk` on attempt 1 (wait=8s / 7s / 6s / 6s), 0 `NAC_MASTER_START_FAILED` |
Live mechanism evidence: the control run's profile-mock log shows three
`REGISTER client=1` but only **one** `NOTIFY op=1/op=2` pair (the one-pair-ever
flaw, live); the treatment runs' mock logs show a fresh anchored pair per
register (`NAC_PROFILE_MOCK_NOTIFY op=1 det=1 n=1..3 ... since_register=15`,
`op=2 ... since_register=45`, `order=before_notify`). The control run's master
log shows the exact pinned B8 cut (…`registerMe`, `registerResetClient`,
`GetSessionState`×2, `SetSessionState`, then no `RequestName org.ovip.uifwk`).

This is the live A/B that `notes/b8-det-2026-12-08.md` §5 planned (its D8:
"that this unsticks the master — OPEN, needs gated A/B"). **Result: the
anchored exactly-once op=1 removes the stall in this lane.** The knob remains
opt-in; no default was changed.

## Runs

| dir | knobs | console facts | verdict |
|---|---|---|---|
| `climate-405-control-r1` | `NAC_MOCK_EXT_TEMP_RAW=117`, `--control LabelToggleButton_QMLTYPE_13=808,671`, no det | `NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185 source=NAC_MOCK_EXT_TEMP_RAW`; `NAC_MASTER_START_FAILED attempts=2`; mock log: 3 REGISTERs, 1 notify pair | MASTER_STALL no-claim, rc=1 |
| `climate-405-control-r2-det` | same + `NAC_PROFILE_DET=1` | master `owned=1 wait=8s attempt=1`, 0 START_FAILED; 405 marker live; `NAC_TILE_CLIMATE_OWNER_PID name=com.ovip.hmi.ClimateService uint32 5270`; show `via=domain … sltShowClimateScreen`; DLT: `DBus service config OK`, `ST_CLIM_*` init, CLAP `dumpQmlTree` (127 lines); app log ends `Segmentation fault` after 2 `eglSwapBuffers` (`draw_fb=0 read_fb=0`) | control click `queued=0 reason=naci_burst_rejected`; `CONTROL_STATE_DELTA status=no_new_stores`; no-claim, rc=2 |
| `climate-405-control-r3-det` | same as r2 (retry) | master `owned=1 wait=7s`; app alive (`owned=1 pid=5154`) but climate stream flapped (`NAC_RT_STREAM_LOST` ×2 + reconnects) | click rejected again (`naci_burst_rejected`); no-claim, rc=2 |
| `settings-tour-b9` | tour env + `NAC_PROFILE_DET=1` | master `owned=1 wait=6s`; **Settings tile `open=True` with a real shipped frame** (`01-settings-open.png`: "Deactivate profile", "Audio settings", "Turn off screen", "No profile", OPTIONS/Profile 1/Profile 2/Profile 3 tab bar; app-rendered nonblack=33786, stream sequence 14–15) | tour hops `not_attempted` (TOUR_LOG serial round trips timed out at 8 s under the CarInfo DateTime signal flood, ~59% of console lines); HOME fail-closed; `pass=false`; offline `b9.json` **NO_CLAIM** (profile-name row ink=0 — panel renders "No profile"; `pclInitLibrary => Application: ovip-sys-hmi-settings` marker missing) |
| `settings-tour-b9-r2` | same + `TOUR_LOG_TIMEOUT=30` | master `owned=1 wait=6s`; settings open again (identical frame sha); serial round trips completed (no timeouts) | **0003 `captured`** (`01-SETTINGS_0003SkinLogic/screen.png`: real panel, sha256 09859ca7…, nonblack=33786); 0006 hop click attempted (plan edge xy=[432,670], OPTIONS tab) but **stale or unchanged frame**; 0014 not reached; `no_claim`. HOME fail-closed; the recorded `NAC_RT_CRASH sig=` console line is a serial-mangling artifact (its sig= value is a fragment of an interleaved CarInfo line), not a real crash |

## What this proves live

1. **Wire signal 405 end-to-end** (r1, r2): `NAC_MOCK_EXT_TEMP_RAW=117` reached
   the helper through the explicit launch-list forward; the helper served id 405
   raw=117 and logged the shipped conversion `tenths=185` with honest
   `source=NAC_MOCK_EXT_TEMP_RAW`.
2. **The B8 master stall is removed by `NAC_PROFILE_DET=1`** (r2, r3, tours):
   4/4 treatment boots owned `org.ovip.uifwk` on attempt 1 vs 5/5 control
   stalls; per-register anchored notify pairs in the mock log.
3. **The real ClimateApplication launches and owns its service** (r2, r3): pid
   attested as owner of `com.ovip.hmi.ClimateService`, real
   `setSignals`/`registerFor` through `com.contiautomotive.sensor`, broker
   session with the master, `sltShowClimateScreen` delivered via domain, DLT
   service-config-OK + ST_CLIM function-model init + QML tree dump.
   `SettingsSharedMemory::getExtTemperatureConfig : 0` in the app log.
4. **The real Settings application opens its shipped primary panel** (tours):
   real app-rendered frame of the 0003 User-profiles screen with the profile
   tab bar; tour 2 additionally **captured the 0003 screen as a tour step**
   (`01-SETTINGS_0003SkinLogic/`, direct-capture, sha256 09859ca7…).

## What is NOT proven (honest no-claim)

- **Interactive climate control.** The climate app's GL rendering never reaches
  its stream in this lane: both swaps log `draw_fb=0 read_fb=0`, the captured
  climate-stream frame is the **carousel** (see `00-before-show.png` etc. —
  NOT the climate UI; the same is true of the older
  `evidence/climate-g4-rct-2026-12-11-slot3/02-climate-final.png`), and the app
  either segfaults after swap#1 (r2) or its stream flaps (r3). At click time the
  stream failed the viewer's liveness check, so the NACI burst was **rejected**
  (`naci_burst_rejected`) — no touch delivery, no repaint, no
  `CONTROL_STATE_DELTA` stores (`stores_delta=0`; the `calls_delta=100` is
  periodic mock traffic, not click-caused). Fail-closed no-claim, twice.
  Pre-existing blocker, unchanged by this lane.
- **Settings 0006→0014 hops and B9 name row.** Tour 1's serial-console log
  round trips timed out at 8 s (CarInfo DateTime signal flood, ~59% of console
  lines, interleaves the console input; the mock has no quiet knob), so no hop
  click was sent. Tour 2 with `TOUR_LOG_TIMEOUT=30` completed the round trips
  and captured 0003, but the 0003→0006 hop click left the frame **stale or
  unchanged** (the app did not navigate; input delivery to the hop coordinate
  unproven), so 0014 was never reached. The offline B9 witness measured the
  profile-name row as empty (the panel renders "No profile"; the
  `pclInitLibrary => Application: ovip-sys-hmi-settings` marker is missing) —
  `b9.json` status NO_CLAIM.
- **CExtTemperature → status-bar propagation**: not observed (master-side
  consumption not re-proven this session).

## Boundary

No source files changed. Only this evidence directory was added. The
`prepare_rt` build churned tracked binaries in the working tree; those were
reverted before commit (build output lives in gitignored
`emulator-rt/images/`). No push.
