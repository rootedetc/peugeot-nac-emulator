# home-fleet-m25 — app OPEN proven; HOME stops at `triggerFilters ret=0`

`vehicle_tested=false`, `installable=false`. One QEMU, slot 1 of 3
(`NAC_QEMU_SLOT_PREF=1`, ports 5555-5561, probe 5605), gate acquired pid 46875,
QEMU pid 46882. Slot-1 lock released, no QEMU of mine left.

## Proved (this run finally exercised the whole HOME path)

**1. The app opens deterministically** (PASS half of the original ticket):

```
SIX PREFLIGHT master_owned=yes after 8s (probes=1)
SIX apps open pixels=4316 ... stream=apps sequence=11
  sha256=3526541d382e709a00cce2d6f011c9b0dd5c72c9b09213e939c65217f7aedd34
SIX RUN SUMMARY boot_time_s=98.7 master_owned=True ckey_save=true
  slt_msa_replies=3 app_launch=True slt_alive=True swap=True pixels=4316 open=True
```

**2. The re-assert works and the master now starts the LUC app.** It fires with
the app's own alive string, not the HMI's, and `start_luc` follows:

```
NAC_HOME_TRACE notify_req req='ovip-sys-radio-app.service' status=192 runup=0
NAC_HOME_TRACE req_reassert name='HmiSessionState' status=192 real=1
NAC_HOME_TRACE start_luc self=0x387780 real=1
NAC_HOME_TRACE notify_req req='ovip-sys-conn-internet-app.service' status=192 runup=0
NAC_HOME_TRACE req_reassert name='ovip-sys-conn-internet-app.service' status=192 real=1
NAC_HOME_TRACE start_luc self=0x387780 real=1
```

This is the open flake from m22b/m24 closed: `mRequestedAppId` is re-asserted
to `ovip-sys-conn-internet-app.service` immediately before notifyAlive, and the
stock show branch runs. (`status=192` is the `+0x29c` word; it is non-zero, so
the status precondition is satisfied — the earlier `status=72` readings were a
different process state.)

**3. The injector and HK gate behave exactly as designed**, 0x24 first then
0x20 as the bounded re-press:

```
NAC_HOME_TRACE force_input self=0x387780 cmd=36 real=1
NAC_HOME_TRACE hks_enable self=0x387780 cm=0x387a24 real=1 after=1
NAC_HOME_TRACE trigger_command self=0x387a24 bytes=00000024 hks=1 real=1
NAC_HOME_TRACE trigger_filters self=0x387a24 cmd=36 flag=0 real=1
NAC_HOME_TRACE filter_ret cmd=36 flag=0 ret=0
...
NAC_HOME_TRACE trigger_command self=0x387a24 bytes=00000020 hks=1 real=1
NAC_HOME_TRACE trigger_filters self=0x387a24 cmd=32 flag=0 real=1
NAC_HOME_TRACE filter_ret cmd=32 flag=0 ret=0
```

`SIX apps HOME command ok=True reply=sent=1 command=36` then
`HOME command retry #1 candidate=32` — the unconditional candidate order works.

## No-claim: HOME, and the exact stop point

```
SIX_HMI_BASE_COUNT=1
SIX_HMI_HOME_COUNT=1        (delta 0 — no new MenuPopup requestShow)
carousel_cmd: 0    emit_entry: 0    emit_words: 0
SIX apps home=False home_proof=host-focus-only (rejected) open=True
```

The chain dies at one instruction's worth of behaviour: **`triggerFilters`
returns 0 for both commands**, so `sgnInputCmdReceived` is never emitted, the
HMI's `CCarouselHandler::sltInputCommandReceived` never runs
(`carousel_cmd` absent) and no `requestShow` is counted. Nothing HMI-side is in
evidence because nothing reaches the HMI.

### Where ret=0 comes from (shipped code, disassembly)

`CommandManager::triggerFilters` @0x37770b24, `local_84` initialised from
"any registered line at all" and set to 1 only on a *match*; the function's
return IS `local_84` (`strle r7,[sp,#0xc]` / `__stack_chk_fail(local_84)`).
The per-line call at 0x37770e58 targets **0x3775bf00**, which is the Qt
`QSlotObject::impl()` trampoline (`ldr r4,[r3,r1]` … `bl`), i.e. the HMI's
connected slot decides, and `ret=0` means the slot did not take the command.

So the remaining question is why the HMI's own registered slot rejects a
`SInputLine(0xf,0,0x24,5,0)` even though `getSteeringwheelType()==0xf` matches
any value. The two candidates that the shipped code exposes:

- `SSWFilter::acceptInput` for `getFaceplateType()==0` requires
  `getPressType()` ∈ {0x1a,0x1e}; the registered line carries 0x24.
- the `inputEventConsumed`/extra-param leg of the same slot.

## Next discriminating observation

`filter_ret` already tells us the slot returned 0; the next probe must log
**inside** `CommandManager::SCommandLine`'s slot call — specifically the
`SInputLine` words the slot receives and the `SExtraParam` it is handed — to
see which of the two legs rejects. That is a trace-shim change, not a new
launch parameter.

## Also fixed in this window (harness)

`3d3dc41` merged main's `PARK_PROBE_OFFSET=50` and kept my pre-spawn port
check: an already-bound probe port now aborts before QEMU exists, naming the
slot. m25's first launch had died on `hostfwd=tcp::5655` (slot 2's base).
