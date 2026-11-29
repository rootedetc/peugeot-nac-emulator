# home-fleet-m27 — NO-CLAIM (fast boot, master owned, app never presented → HOME skipped)

`vehicle_tested=false`, `installable=false`. Slot 1 (`NAC_QEMU_SLOT_PREF=1`,
ports 5555-5561, probe 5605, SMP=1). Gate acquired pid 82689, QEMU pid 82695.
Slot-1 lock released; no QEMU of mine left. One boot (the retry was not needed).

## What the boot did

```
SIX PREFLIGHT master_owned=yes after 9s (probes=1)
boot_time_s=89.3 master_owned=True ckey_save=true
app_launch=True slt_alive=True stream_connected=True swap=False pixels=0
SIX apps APP TIMEOUT pixels=0   -> open=False, HOME skipped
```

So this was **not** the master-init stall (89.3 s, owned in 9 s). The new
failure is downstream: the app launched, registered and connected its stream,
but no app frame was ever presented, so the witness correctly refused to send
HOME. `NAC_HOME_PROBE` therefore never fired (no command), and no delta exists.

## The re-assert behaved correctly — with one honest caveat

```
notify_req req='ovip-sys-hmi-settings.service' status=104 runup=1
req_reassert name='ovip-sys-conn-internet-app.service' status=104 real=1
NAC_TILE_APP_REGISTERED tile=apps after=0s own=1
NAC_TILE_LUC_REARM tile=apps attempt=1 unit=ovip-sys-conn-internet-app.service registered=1
NAC_TILE_APP_SHOWN tile=apps attempt=1 after=0s
NAC_RT_STREAM_CONNECTED=10.0.2.2:5560
```

The re-assert fired for the app's own name, but the notify that carried it
observed **`runup=1`** (`+0x1c9` already set), and in that state the stock
`notifyAlive` show branch is skipped by its own guard. `NAC_RT_RUNUP_HOLD=1`
was in the env and the shim loaded, yet **no `NAC_RUNUP_HOLD defer_s=` line
exists in this run** — so it never actually deferred `setRunupComplete`, and
`runup_done after=1` shows the byte was set early.

This is the same in m25 (which opened) and m27 (which did not): in m25 the app
notify arrived with `runup=0`, in m27 with `runup=1`. The deciding variable is
therefore **whether the app's `sltAlive` lands before the HMI's own
`setRunupComplete`**, i.e. a start-up race, not the HOME plumbing.

Honest limit: I cannot attribute the missing `defer_s` line to the HMI path
from this run (the hold shim may be loaded but not reached, or the HMI may run
its run-up elsewhere); that is the next probe, not a conclusion.

## Why no app frame (second, independent problem)

`NAC_RT_GLDIAG swap#0..#2` and `NAC_HMI_TRACE render` in this run belong to the
**HMI** (`screens=0`, HMI trace lines), not the app. The app only reached
`NAC_RT_STREAM_CONNECTED` on 5560; it never swapped its own surface, so the
`apps` stream delivered nothing and the witness kept the HMI carousel frame
(all saved PNGs share one sha256). m23 had exactly this signature too.

## No-claim

`open=False`, `home=False`, `home_proof=none`, `home_cmd=False`.
`NAC_HOME_PROBE` appears only in the echoed env line — neither probe A
(`triggerFilters flag=1`) nor probe B (line replay) executed, so the
`filter_ret` question from m25 remains open.

## Next discriminating observations (in order)

1. **Why the app never swaps** in ~half the boots even with the master owned —
   that alone blocks every HOME run. It is the same class as the m23
   "swapped on 5560 but capture saw carousel" note.
2. **Why `NAC_RUNUP_HOLD` reports no `defer_s`** while `runup_done after=1`
   fires: if the shim is not reached, the `runup=1` guard silently blocks the
   show even with the re-assert working.

Both are guest-timing questions; neither is fixed by another HOME attempt.
