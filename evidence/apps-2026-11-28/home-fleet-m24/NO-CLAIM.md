# home-fleet-m24 — NO-CLAIM (same master-init stall; the new code was never reached)

`vehicle_tested=false`, `installable=false`. One QEMU through `tools/qemu_gate.sh`
(gate acquired pid 40254 after carplay released it, QEMU pid 40320, lock
released, no QEMU left running).

## Verdict

The unconditional re-assert and the 0x24-first candidate are in this payload and
in this run's config, but **no HOME code path executed**: the master never
owned `org.ovip.uifwk`, the witness stopped at preflight, the app never
launched. Nothing about the ladder or the counted delta can be reported.

## What ran, verbatim

```
NAC_MASTER_PROBE t=712 socket=1 listnames=1 path=/run/dbus/system_bus_socket
NAC_MASTER_BUS_WAIT wait=0s ready=1
NAC_MASTER_START attempt=1 t=712 ... UIFwkMasterProcess -platform offscreen
NAC_MASTER_PID attempt=1 pid=843
NAC_MASTER_WAIT owned=0 wait=60s attempt=1
NAC_MASTER_RETRY reason=not_owned attempt=2
NAC_MASTER_PID attempt=2 pid=1291
NAC_MASTER_WAIT owned=0 wait=60s attempt=2
NAC_MASTER_START_FAILED attempts=2
NAC_RT_NSM_DRIVE_STARTED
NAC_RT_NSM_DRIVE attempt=1
NAC_RT_NSM_DRIVE_TIMEOUT attempts=120
NAC_W1_BROKER_MASTER_ABSENT wait=30s
NAC_MOCK_NET_MASTER_OWNER=0 name=org.ovip.uifwk
PRE_MASTER_STATE=ABSENT   (every probe)
SIX PREFLIGHT DEADLINE after 120s (probes=9, no OWNED); no click, no-claim
SIX RUN SUMMARY boot_time_s=206.4 master_owned=False ... open=False home=False
```

The master process was **alive** for the whole window (`NAC_MOCK_PIDS t=20s..160s
master=843/1291`) while never taking the name — the same signature as m22b
(191.2 s), not as m23 (82.2 s, owned in 33 s).

## What this changes in the diagnosis — NSM_DRIVE is NOT the gate

m24 is the first run where the NSM drive actually had time to work: it issued all
120 rounds of `SetApplicationMode/SetNodeState(3,5)/SetSessionState` and the
name was still absent (`NSM_DRIVE_TIMEOUT`). m23 owned the name on the **first**
probe, before any NSM call. Together:

- NSM state is **sufficient but not necessary**: it cannot be what gates
  registration, and driving it harder does not rescue a stalled boot.
- The discriminator remains whether the boot reaches the name at all
  (82 s owned vs 191/206 s never owned).

## Not attributable to the new code

The shim loaded in both target processes (`NAC_HOME_TRACE loaded=1` ×28, master
pids 843/1291, HMI pid 5072/5193) but no `notify_alive` fireable event happened
because the master never reached its client handling. The re-assert lives inside
`HMIMaster::notifyAlive`, so it cannot run if nothing ever calls `notifyAlive`.

Host load was **not** extreme (`load average 2.63` on 10 cores), so "loaded host"
is not a satisfying explanation here; the preserved master stderr was again not
collected by the guard (`no NAC_MASTER_STDERR lines`), so the reason the process
lives without registering is still unknown.

## Next discriminating observation (no retry-guessing tonight)

1. Capture the master's own stderr on a failing boot (the guard's
   per-attempt stderr file was not surfaced into this evidence; that is a
   harness gap worth closing before another HOME run).
2. If it is empty, the process is most likely blocked in init before any Qt
   logging (e.g. waiting on a service); the next probe is its thread stacks,
   not another HOME run.

No QEMU left; gate free.
