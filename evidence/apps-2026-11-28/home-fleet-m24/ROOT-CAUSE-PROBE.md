# Master-init stall — root-cause probe (offline, m23 vs m24 stderr diff)

`vehicle_tested=false`, `installable=false`. No QEMU was run for this file.

## Method

The guard preserves the master's own stderr per attempt
(`/tmp/nac-master-stderr.attemptN.log`, surfaced as `SIX_MASTER_ATTEMPT1` …
`_END` and `SIX_MASTER_TAIL` by `nac-evidence.sh`), so both runs can be diffed
directly although no timestamps are emitted per call.

- fast boot, owned: `evidence/apps-2026-11-28/home-fleet-m23`
  (`SIX_MASTER_TAIL` block, boot 82.2 s, owned in 33 s, attempt 1)
- stalled boot: `evidence/apps-2026-11-28/home-fleet-m24`
  (`SIX_MASTER_ATTEMPT1` = attempt 1 pid 843, `SIX_MASTER_ATTEMPT2` = pid 1291,
  boot 206.4 s, never owned)

## Result — the sequences are identical up to one point

Both boots issue the same init calls: `NameHasOwner`, `GetNameOwner`,
`getSockAddress`, `registerFor`, `onRegisterApplication`, `setSignals` ×2,
`GetNodeState`, `RequestName`, `RegisterShutdownClient`, `RegisterSession` ×2,
`registerMe` (ProfileManagement), `registerResetClient`
(ResourcesResetManager), `GetSessionState` ×2, `SetSessionState`, `setSignals`.

**Fast boot then continues:**
```
SetSessionState                     (NSM Consumer)
setSignals  (sensorserver)          <- last common call
RequestName                         (org.ovip.uifwk  <- registration!)
onRequestApplicationDetails         (ApplicationExecutionControl)
setSignals
setSignals
NAC_HOME_TRACE notify_alive ...
```

**Stalled boot (both attempts) ends:**
```
SetSessionState
setSignals
setSignals
setSignals                          <- last line, then silence forever
(no RequestName, no onRequestApplicationDetails)
```

So the master dies/blocks in its init sequence **immediately before its own
`RequestName`**, i.e. before it would ever own `org.ovip.uifwk`. Everything
after that point (client handling, `notifyAlive`, LUC show, the HOME path) is
unreachable in a stalled boot.

## What is ruled out

- **Not a missing service name.** In the stalled boot the sensor peer is up
  and answering: `NAC_MOCK_VEHICLE_READY`, `getSockAddress`,
  `registerFor` and `setSignals` all complete
  (`NAC_MOCK_VEHICLE_CALL … member=setSignals`). ProfileManagement and
  ResourcesResetManager register (`registerMe`, `registerResetClient`) before
  the stall.
- **Not NSM.** m24 ran the NSM drive to exhaustion
  (`NAC_RT_NSM_DRIVE_TIMEOUT attempts=120`) with no effect; m23 owned the
  name on the very first probe, before any NSM call.
- **Not host load alone.** m24 ran at `load average 2.63` on 10 cores.

## Still unknown (honest)

Why the same call sequence stops before `RequestName` on ~half the boots. The
process stays alive (`NAC_MOCK_PIDS` shows the pid for 160 s+), so it is
blocked or in a retry loop rather than crashed — but the stderr carries no
error line and no timestamps, which is exactly what a next probe must change
(e.g. thread stacks of the live pid, or a timestamped call trace).

## What was changed (bounds the damage, does not fix the cause)

- `tools/six_tile_witness.py`: one labelled boot retry
  (`SIX_BOOT_RETRY reason=no_master attempt=2 first=<dir>`), only for a
  no-claim tagged `no-master`; the first attempt keeps its own evidence
  directory and no-claim. `SIX_BOOT_RETRIES=0` disables.
- `emulator-rt/guest/hmi-start.sh`: `NAC_MASTER_SVC_WAIT` (bounded, 20 s)
  waits for ProfileManagement / ResourcesResetManager / sensor before the
  first start, logging `NAC_MASTER_SVC_WAIT wait=Ns missing=…`. Read-only
  `NameHasOwner` probes; nothing is owned or faked. It is insurance only —
  the diff above shows the services were already answering.
