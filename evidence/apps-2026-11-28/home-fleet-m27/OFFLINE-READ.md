# m27 offline read — the app's sltAlive DID reach the master; `runup=1` blocked the show

`vehicle_tested=false`, `installable=false`. Pure re-read of the existing
console of `evidence/apps-2026-11-28/home-fleet-m27` (one boot, slot 1, 89.3 s,
master owned in 9 s). No QEMU.

## Q1 — did the app's sltAlive reach the master? **Yes.**

Grouped by `notify_alive` event, in order (210 `NAC_HOME_TRACE` events,
11 notify groups in the retained window):

```
-- notify #3  start_luc=0
   notify_ids cid_str='-2977-1' name_str='ovip-sys-conn-internet-app.service'
   notify_req req='ovip-sys-hmi-settings.service' status=104 runup=1
   req_reassert name='ovip-sys-conn-internet-app.service' status=104 real=1
-- notify #4  start_luc=1
   notify_ids cid_str='HMIInternalApplication' name_str='HmiSessionState'
   notify_req req='ovip-sys-radio-app.service' status=104 runup=0
   req_reassert name='HmiSessionState' status=104 real=1
```

The app's own alive string arrives with a real ClientId (`'-2977-1'`), so
`sltAlive` is delivered to `HMIMaster::notifyAlive` — this is **not** "the app
never talked to the master".

## Q2 — did req_reassert / start_luc fire? **reassert yes, start_luc no (for the app).**

Every app-name group is `start_luc=0`; every HMI group is `start_luc=1`:

| run | app-name notifies | their `notify_req` | start_luc |
|---|---|---|---|
| m25 (**opened**) | 5 | `req='ovip-sys-conn-internet-app.service' status=192 **runup=0**` | **1** |
| m27 (**no frame**) | 5 | `req='ovip-sys-hmi-settings.service' status=104 **runup=1**` | **0** |

`req_reassert` fired correctly in both (`status=104`, `real=1`), so the
re-assert is working; it is the *guard after it* that declines.

## Mechanism (shipped code, not inference)

`HMIMaster::notifyAlive` @0x37764304:

```
0x3776440c  ldr  r0, [r4, #0x29c]      ; status word
0x37764414  beq  0x37764424            ; == 0 -> skip entirely
0x37764418  ldrb fp, [r4, #0x1c9]      ; run-up byte
0x3776441c  cmp  fp, #0
0x37764420  beq  0x37764454            ; == 0 -> go match + startLUCApp
0x37764424  ... return                  ; != 0 -> LEAVE WITHOUT SHOWING
```

So with `+0x1c9 != 0` the show branch is unreachable, which is exactly what
`runup=1` reports. The app's alive therefore lands but is *not allowed* to
start the LUC app.

## Why `runup` differed

`+0x1c9` is set by `CHMIInternalApplicationMain::setRunupComplete()`. In m27 the
app's notify arrived **after** that call (`runup=1`); in m25 it arrived before
(`runup=0`). It is a start-up ordering race between the app's `sltAlive` and
the HMI's own run-up completion — not a HOME-plumbing fault.

`NAC_RT_RUNUP_HOLD=1` was set and `NAC_RUNUP_HOLD loaded=1` appears twice, yet
there is **no `NAC_RUNUP_HOLD defer_s=` line** and no `swallowed`/`fired`
either: the shim was loaded but never entered `setRunupComplete`. Honest
conclusion: **the hold shim did not take effect in this run**, which is a second,
separate finding — the deferral mechanism that was supposed to make `runup`
stay 0 is not being exercised.

## Verdict on the two questions asked

- Old requested-id flake? **No.** The requested id was re-asserted to the app's
  name immediately before the notify (`req_reassert … internet-app …
  real=1`); the block is the run-up byte, not the id.
- App never drawing? **Also yes, downstream.** The app reached
  `NAC_RT_STREAM_CONNECTED=10.0.2.2:5560` but never swapped its own surface;
  the `NAC_RT_GLDIAG swap#*` and `NAC_HMI_TRACE render` lines in this run are
  the **HMI's** (`screens=0`). With `start_luc=0` the master never launched it,
  so "no frame" is a *consequence* of `runup=1`, not an independent fault.

## Next discriminating observation (no boot needed to design)

`runup_done … after=1` fires 4× while `NAC_RUNUP_HOLD` never logs `defer_s` —
so probe why the hold never defers: either `setRunupComplete` is reached through
a path the shim does not interpose, or the shim is loaded into a process other
than the one that runs it. Both are answerable from the existing logs plus one
targeted shim marker, before spending another slot.
