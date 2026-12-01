# host-harness — the new guard order exercised on the HOST (no guest, no claim)

`vehicle_tested=false`, `installable=false`. This is **not** a boot result: it
runs the real `start_master_guarded()` snippet extracted verbatim from
`emulator-rt/guest/hmi-start.sh` (between `master_sock_path()` and the
T-BOOT-4 block) under a local shim: `dbus-send` answers `NameHasOwner` from a
shell list, `pidof` from a variable, `sleep` returns at once. No bus exists, so
nothing is faked on a real bus — the run only proves which branch prints what.
The guest verdict (owned/not, boot time) comes from the gated runs in
`../attempt*/`.

| case | input | marker lines observed | branch proven |
|---|---|---|---|
| 1 healthy (`case1.log`) | both names owned, both mock pids alive | `NAC_MASTER_MOCK_OWNER name=com.ovip.afw.ProfileManagement owned=1 pid=3681 lived=1 wait=0s` · `NAC_MASTER_MOCK_OWNER name=com.contiautomotive.sensor owned=1 pid=3682 lived=1 wait=0s` → `NAC_MASTER_START attempt=1` | no restart is attempted when both mocks are up and own their names |
| 2 name missing, mock alive (`case2.log`) | ProfileManagement unowned, pid alive | `NAC_MASTER_MOCK_OWNER name=com.ovip.afw.ProfileManagement owned=0 pid=3787 lived=1 wait=8s` → `NAC_MASTER_START attempt=1` | the wait is bounded (8 s) and the start goes ahead; a live mock is not restarted |
| 3 mock dead, restart works (`case3.log`) | pid file points at a gone pid | `NAC_MASTER_MOCK_DEAD name=com.ovip.afw.ProfileManagement owned=1 pid=99999998 lived=0 wait=8s` · `NAC_MASTER_MOCK_RESTART reason=not_live name=com.ovip.afw.ProfileManagement what=profile attempt=1` → `STUB_START_PROFILE_MOCK` → `NAC_MASTER_START attempt=1` | a dead mock is restarted **once** through its own starter |
| 3b restart yields nothing (`case3b.log`) | dead pid, starter makes no process | `NAC_MASTER_MOCK_DEAD … lived=0` · `NAC_MASTER_MOCK_RESTART … attempt=1` · `NAC_MASTER_MOCK_RESTART_FAILED name=com.ovip.afw.ProfileManagement owned=0` | exactly one restart attempt, failure reported, boot continues |

Also visible in every case (from the same run):

- `NAC_MASTER_CENSUS attempt=1 bus=… mocks=3681,3682 carinfo=… sensor=… appfwk=…`
  — the pid census printed just after each `NAC_MASTER_START`;
- the post-verdict watcher names who is gone instead of leaving it to
  inference: `NAC_MASTER_WATCH died at=0s name=UIFwkMasterProcess pid=3729`
  (case 1: the stub "master" is not the real binary, so it is gone at once; in
  a guest the `lived=`/`comm=` fields of `NAC_MASTER_WAIT` are the truth);
- one watcher per boot: the second attempt logs
  `NAC_MASTER_WATCH_SKIPPED reason=already_running`.

Files: `f3-guard-snip.sh` (the extracted snippet), `f3-guard-run.sh` +
`f3-guard-run-case3.sh` / `f3-guard-run-case3b.sh` (drivers), `dbus-send`,
`pidof`, `sleep` (the host shims), `case1.log`, `case2.log`, `case3.log`,
`case3b.log`. Reproduce from this directory:
`F3_OWNED="com.ovip.afw.ProfileManagement com.contiautomotive.sensor" F3_PIDOF=9999999 ./f3-guard-run.sh`.
