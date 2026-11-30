# probe-sbx-b8diag — B8 attribution boot on the sandbox (master stalls before RequestName, then dies)

`vehicle_tested=false`, `installable=false`. One gate slot (slot 1, ports
5555+), QEMU 10.0.13 private prefix, `snapshot=on`, diagnostic combined lane
(`NAC_RT_MODE=combined`), `NAC_RT_SMP=2`, `NAC_RT_HMI_TAIL=1` so the master's
own stderr is on the console. Driver scripts committed here: `run_b8diag.sh`
(boot), `b8diag_driver.py` (waits for `NAC_MASTER_START_FAILED`, then writes
dump commands into the run's `extra.cmd` mailbox). QEMU stopped by the
operator after the dumps; gate lock released; no QEMU left running.

## What was observed (verbatim markers in `console.log`)

- Master starts fine through the fake-unit wrapper:
  `NAC_FAKE_UNIT ok unit=ovip-sys-hmi-uifwkmasterprocess.service pid=1172/1472 path=/system/...`
- Master's own stderr (`/tmp/nac-hmi-master.log`, 4098 B; attempt1 copy 1594 B)
  ends after: `open64 .../resource-table-cfg.itz rc=15/16`,
  `.../shared_public/wt.itz rc=41`, `wt.itz-journal rc=42`,
  `open64 .../shared_public flags=0 rc=43`, then DLT FIFO warnings. **No
  `method=RequestName`, no `org.ovip.uifwk` request, no Qt qWarning.**
- While stalled, master pid 1472: `State: S (sleeping)`, threads
  `wchan=poll_schedule_timeout` (x4), `pipe_wait`, `futex_wait_queue_me` —
  blocked, not crashed. Later `pidof UIFwkMasterProcess` returns **empty**:
  the process is gone by the final dump (dies after the stall).
- `NAC_MASTER_WAIT owned=0 wait=60s attempt=1` and `attempt=2`, then
  `NAC_MASTER_START_FAILED attempts=2`. `NAC_MASTER_SVC_WAIT wait=20s
  missing= com.ovip.afwk.ResourcesResetManager` (ProfileManagement and
  sensor WERE owned by then).
- Bus `ListNames` dump: `com.ovip.afw.ProfileManagement(Service)`,
  `com.contiautomotive.sensor(s)`, `com.ovip.afw.ApplicationExecutionControl`,
  `org.genivi.NodeStateManager`, `org.genivi.NodeStartupController1`,
  `com.contiautomotive.carinfo`, `com.contiautomotive.WIFI.MgrService`,
  `org.ovip.uifwk.hmilc` present; `org.ovip.uifwk` absent (always).
- AEC `onRegisterApplication` calls from :1.99/:1.128/:1.174/:1.942/:1.1020 are
  seen by the regreply shim; `REGREPLY_TICK ... seen=6 answered=3` (later
  seen=8 answered=5) — some calls answered, none from a uifwk owner.
- NSM signals flow (`NodeState i2..i5`, `SessionStateChanged LUCRegisterSession`
  etc. in the dbus-watch log).

## Inference (labelled as such)

The master blocks in `poll` after opening its `wt.itz` resource table and
before its own `RequestName` — i.e. inside AFW init on this host, waiting on
something that never completes under this slow TCG sandbox (owner Mac owns the
name in 28-35 s). It later exits. This matches the m23/m24 diff (stall point
between `sensorserver setSignals` and `RequestName`) and the 2026-11-28
sandbox `sig=11` in `ld.so` crash-report note.

## Next discriminating observation

SIGUSR1 pc/wchan dump of the master **while stalled** (the
`master_stall_probe.py -A` design; its earlier run `probe-sbx-a1` ended before
the dump phase — its `probe.json` shows `master_owned_attempt1=false`,
`dump_markers=[]`). On this host: preload `libNacMasterStallDump.so` via
`NAC_MASTER_PRELOAD`, start the master, send SIGUSR1 at `NAC_MASTER_START+60s`,
read the dump from `/tmp/nac-hmi-master.log`.

## No-claim

Nothing here claims a fix or a pass for any lane; it attributes where the
sandbox boot stalls. B1/B2/B5 runtime verdicts remain pending on a
master-owning host (commands in
`evidence/apps-2026-11-29/home-sbx-probe1/NO-CLAIM.md`).
