# w6-luc-target-1 — shim target synthesis attempt #1 (2026-11-26 evening)

Gated apps witness boot, one QEMU (gate held, snapshot=on):
`NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1 NAC_RT_DLT=1 SIX_TILES=apps`.
Apps tile still FAIL (0 px, strict witness pass=false) — diagnostic boot.

## What was attempted

`nac_systemd_shim.c` v3: after NSC calls `Manager.Subscribe`, synthesise the
real-systemd startup of `focussed.target`, `unfocussed.target`,
`lazy.target` with `Manager.JobRemoved` + an `active` unit object, so the
NSC `target_startup_monitor` can raise NSM node state
`2 -> 3 -> 4 -> 5` (upstream GENIVI `target-startup-monitor.c` semantics).

## What happened

1. The shim answered `Properties.GetAll` (twice: two NSC GDBus manager
   proxies) and `Subscribe` (twice), then the emitter thread sent
   `focussed.target` `JobRemoved` + `PropertiesChanged`:
   `NAC_SYSTEMD_SHIM target_start unit=focussed.target job=...`.
2. **Only the first synthesized target was emitted, then the shim process died.**
   A live `dbus-send ... Manager.GetUnit` from `extra.cmd` later returned
   `org.freedesktop.DBus.Error.Spawn.ChildExited: Process
   org.freedesktop.systemd1 exited with status 1`; `NameHasOwner
   org.freedesktop.systemd1 -> false`; the pid file pointed at a gone pid.
3. NSC did not log `Creating D-Bus proxy`/`Active state of unit changed`
   (target monitor never processed a JobRemoved) and NSM stayed
   `GetNodeState=(2,1)` in both probe samples. LUC persistence files still
   absent, so still no `StartUnit`.
4. Most likely cause of the death: the emitter ran in a **second thread** and
   libdbus in this guest is not thread-initialised (cross-thread
   `dbus_connection_send/flush` while the dispatch thread is inside
   `read_write_dispatch`). Reworked: v3b schedules the synthesis from the
   dispatch loop itself, with a 30 s keepalive log and 9 spaced events
   (each target 3x) to survive the asynchronous GDBus match-rule install.

## Also fixed this cycle (important, explains the "NSC spawn freeze")

`emulator-rt/guest/hmi-start.sh` lost the trailing backslash after
`start_native nsc /bin/busybox env` in commit `6d086fd` (trailing space
instead). That made `busybox env` run as the "NSC" and then executed the real
NSC **synchronously in hmi-start.sh**, so the lane blocked forever right
before `NAC_RT_NSC_STARTED` — exactly the freeze documented in
`evidence/w6-apps-shim6..14-frozen` and attributed to a host/kernel TCG
deadlock. Restored the continuation with a load-bearing comment.

## Raw evidence

- `console-final-end.log` — full console (probe samples + shim log + DLT).
- `summary.json`, `witness.log`, PNGs — strict witness result (apps FAIL).
- `01-apps-timeout.png` — carousel with sidebars only, no app frame.

vehicle_tested=false, installable=false, installability_verified=false.
