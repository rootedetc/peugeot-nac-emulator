# home-fleet-m28 — launch refused by another lane's QEMU on the probe port (no boot)

`vehicle_tested=false`, `installable=false`. Slot 1 granted and acquired
(pid 96390), QEMU pid 96395. The QEMU died immediately, the slot-1 lock was
released, and no QEMU of mine remains.

## Exact failure

```
qemu-system-arm: -nic user,model=imx.enet,hostfwd=tcp::5605-:10.0.2.15:5605:
Could not set up host forwarding rule 'tcp::5605-:10.0.2.15:5605'
```

`lsof -nP -iTCP:5605 -sTCP:LISTEN` at the time:

```
qemu-syst 87375 marko 14u IPv4 ... TCP *:5605 (LISTEN)
```

Another lane's QEMU already held the **wildcard** `*:5605`, which is this
slot's park-probe port (`PARK_PROBE_OFFSET=50` from the slot-1 stream base
5555). The witness reported `[Errno 32] Broken pipe` because the console
closed before the initramfs shell answered — the same signature as the first
m25 attempt, and the same root cause class.

## Why my own guard did not prevent it

The pre-spawn check added in `3d3dc41` bound **127.0.0.1** with `SO_REUSEADDR`.
On macOS that bind succeeds even when another process listens on `*:5605`, so
the check passed and QEMU then failed inside the NIC setup. The check was
asking the wrong question, not merely in the wrong place.

Fixed in `696d2b7`:

- probe `0.0.0.0` first (the address QEMU binds), then `127.0.0.1`;
- no `SO_REUSEADDR`, because the question is whether the port is free;
- `NAC_QEMU_ARGV_DRY=1` for argv-only callers (tests/dry runs), so the
  production launch path stays strict;
- tests: wildcard-listener detection, plus the argv tests opted into dry mode
  and an explicit teardown so they no longer depend on a neighbour's sockets.

## No-claim

No boot occurred, so nothing was learned about the run-up clear
(`NAC_HOME_TRACE runup_cleared`) or the filter probe. The changes from
`b9b55f8` (deterministic run-up clear) and `0034f1dd…`/`16188 B`
`libNacHomeTrace.so` are in the payload waiting for a clean launch.

## State at hand-off

- `lsof -iTCP:5605` : free — no listener.
- no `qemu-system-arm` process from this lane; no `nac-qemu-gate.lock.slot1`.
- 536 tests green.

## Next

Re-run the identical m28 command. With `696d2b7` a collision now aborts before
QEMU is spawned and names the port, so a lost slot is impossible for this
reason; if the port is taken again the run stops with a clear message instead
of burning a boot.
