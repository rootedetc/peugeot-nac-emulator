# w6-luc-target-2 — shim target synthesis attempt #2 (2026-11-26 evening)

Same gated apps-witness boot as `w6-luc-target-1`
(`NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1 NAC_RT_DLT=1 SIX_TILES=apps`).
Apps still FAIL (0 px, strict witness pass=false) — diagnostic boot.

## What was attempted

Shim v3b: the three startup targets are synthesized from the shim **dispatch
loop** (no worker thread) with a 30 s keepalive, each target sent 3x.

## Result

- The shim stayed alive through `Subscribe`, scheduled the synthesis and sent
  the first `focussed.target` `JobRemoved` + `PropertiesChanged`, then the
  systemd1 name was gone again: live `NameHasOwner org.freedesktop.systemd1 ->
  false`, pid file pointed at a dead pid, bus reported
  `Spawn.ChildExited ... exited with status 1`.
- The shim log stops immediately after the first signal pair (no more
  keepalives), i.e. the process/connection dies at the first synthesized
  signal — not a threading issue.
- Reproduced in isolation in the same guest: start
  `NAC_SYSTEMD_SHIM=1 LD_PRELOAD=libNacSystemdShim.so busybox sleep 25`, call
  `Manager.Subscribe` via dbus-send; the shim emits one signal pair and is
  gone within 10 s (`ALIVE_AFTER:` empty).

## Root cause (fixed after this boot)

The synthesized unit object path was
`/org/freedesktop/systemd1/unit/focussed.target` — **`.` and `-` are not valid
D-Bus object-path characters**. The bus daemon treats a message with an invalid
object path as a protocol violation and disconnects the sender; libdbus
connections returned by `dbus_bus_get()` exit the process on disconnect
(`exit(1)`), which exactly matches the observed death right after the first
signal. Fixed in the next build: systemd-style `_xx` hex escaping for every
non-`[A-Za-z0-9_]` byte (so `focussed.target` ->
`/org/freedesktop/systemd1/unit/focussed_2etarget`), and the same escaping is
used by the `GetUnit` reply. `ListJobs` now also returns its real `a(usssoo)`
signature instead of `a(ss)`.

## Also added (not exercised in this boot)

- `emulator-rt/guest-src/nac_luc_seed.c` (+ `services.d/96-luc-seed.sh`,
  opt-in `NAC_RT_SEED_LUC=1`): makes the real NSC
  `BeginLUCRegistration -> RegisterWithLUC(a{ias}) -> FinishLUCRegistration`
  calls (the same three calls the HMI master makes in production) so the real
  NSC writes `/var/lib/node-startup-controller/last-user-conext`, then
  restarts the NSC so its luc-starter replays the LUC via the shim
  (`StartUnit luc@...`). Next cycle.

vehicle_tested=false, installable=false, installability_verified=false.
