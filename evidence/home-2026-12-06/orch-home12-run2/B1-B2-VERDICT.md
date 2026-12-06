# B1/B2 verdict — HOME dispatch proven; HMI exits 139 on the first dispatch

**Run:** 2026-12-06 W1, host_class=owner-mac qemu=11.1.4 **slot=3**
**Command:**
`NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=3 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 SIX_TILES=apps SIX_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=1 NAC_HOME_SSW=1,0x24,5 SIX_BOOT_RETRIES=2 SIX_EVIDENCE=$PWD/evidence/home-2026-12-06/orch-home12-run2 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py`

**Honesty:** `vehicle_tested=false`, `installable=false`. B1 leg 1 and B2 are MET.
HOME (leg 3) is **no-claim**: the counted HMI-side `requestShow` did not rise because the
HMI process exited 139 after the first dispatch. No pass is claimed from pixels alone.

## Boot

- `master_owned=yes after 9s`; carousel frame `00-carousel.png` nonblack=466755 seq=8.
- Apps open: `01-apps-open.png` nonblack=340207 seq=15, `pixels=4316`, bridge/GL swap real.
- One boot only: no B8 retry (`SIX_BOOT_RETRIES=2` unused).

## B1 leg 1 — MET (stock broker path, `console-final.log`)

```
2226 NAC_HOME_TRACE trigger_command self=0x1163a1c bytes=00000024 hks=1 real=1
2234 NAC_HOME_TRACE trigger_filters self=0x1163a1c cmd=36 flag=0 real=1
2236 NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
2238 NAC_HOME_FILTER name=faceplate ret=1 line=0000000f,00000000,00000024,00000005,00000000,011eeec0,00000001,00000020
2250 NAC_HOME_FILTER name=ssw       ret=1 line=0000000f,00000000,00000024,00000005,...
2252 NAC_HOME_FILTER_STATE where=ssw_after self=0x1163a38 +4=1 +8=36 +c=5
2254 NAC_HOME_FILTER name=audio     ret=1 ...
2256 NAC_HOME_FILTER name=displayctx ret=1 ...
2258 NAC_HOME_FILTER name=steering  ret=1 ...
    NAC_HOME_LINE get=hnet_flux self=0x11f3234 ret=36 real=1
    NAC_HOME_LINE get=press_type self=0x11f3234 ret=5 real=1
2264 NAC_HOME_TRACE emit_entry self=0x1163a1c out=0x11f3250 in=0x11f3234 real=1
2266 NAC_HOME_TRACE emit_words out=20000000,00000000,b2000000,... in=0f000000,00000000,24000000,05000000,...
2418 NAC_HOME_TRACE filter_ret cmd=36 flag=0 ret=1
2599 NAC_HOME_PROBE flag cmd=36 flag=1 ret=1
```

Every `InputEventsFilter::acceptInput` return for the carousel HOME line
`0f,00,24,05,00` is 1 (`faceplate ssw audio displayctx steering`), with the line
words logged. The emit is the registered output line `20,00,b2`, i.e. the stock
HMI command 0x20. The second HOME registration (same input, display type 0,
output `02,00,2d26`) is correctly vetoed by `displayctx` on the app screen, so
exactly the HOME line is dispatched.

## B2 — MET

```
3545 NAC_HOME_TRACE runup_cleared prev=1 now=0 name='ovip-sys-conn-internet-app.service'
```

The shim cleared `HMIMaster[+0x1c9]` at an app `notifyAlive` (the app opened
`pixels=4316`), which is the B2 acceptance marker.

## Leg 3 (HOME) — NO-CLAIM

```
2160 SIX_HMI_BASE_COUNT=1
2458 NAC_RT_COMBINED_EXIT=139          # HMI process exit = SIGSEGV
3580 SIX_HMI_HOME_COUNT=1             # unchanged
4004 SIX_HMI_HOME_COUNT=1             # unchanged after the 0x20 retry too
```

`01-apps-home.png` is a real non-black HMI frame (nonblack=466755, seq=20) but
the HMI had already died, so it is a frozen stream; the witness correctly
rejects it as `home_proof=host-focus-only (rejected)`. The counted requestShow
did not increase: the HMI never reached `ScreenManager::requestShow` after the
dispatch.

### HMI crash detail (`console-final-end.log`, SIX_HMILOG tail)

```
/usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1[0x37552ecc]
/usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1[0x375530cc]
/lib/libc.so.6(__default_sa_restorer_v2+0x0)[0x34f9fdb0]
Segmentation fault
```

Those two frames resolve to `uifwk::utils::installBacktracer()` /
`uifwk::utils::Backtracer::Backtracer()` (`libHMIUtils.so.1.0.0`), i.e. the stock
backtracer's own frames, not the fault site. The bridge crash reporter
(`NAC_RT_CRASH pc/lr/sp`) was compiled out by `NAC_RT_MINIMAL=1`, so the fault PC
is not captured.

Timing/correlation: the same `NAC_RT_COMBINED_EXIT=139` appears ~1 s after the
first `filter_ret … ret=1` in **both** dispatch runs (run1-attempt2 and run2),
and does **not** appear in the earlier HOME runs `mac-home-probe3` /
`mac-home-ssw3`, where every `filter_ret` was 0. Causation is not proven, but
the HMI crash is now the only thing between a successful dispatch and a counted
HOME.

## New offline finding — why the broker command can never configure SSW

`CommandManager::commandReceived` (decomp `hmimaster-full.c`, `setSSWInput` call
at `37771416`, `triggerFilters` at `377714??`) reconfigures the SSW filter from
the InputCommand bytes on **every** command:

```
SSWFilter::setSSWInput(cm+0x1c, byte[1], byte[2], (signed char)byte[3]);
triggerFilters(cm, (signed char)byte[3], byte[4] == 1);
```

The broker packs only 4 bytes `{00,00,cmd,00}`, so it sets
steering=`byte[1]`=0, hnetFlux=`byte[2]`=cmd, press=`byte[3]`=0 and flag=0 —
a shape that cannot match the registered HOME line (steering wildcard 0xf,
hnetFlux 0x24, press 5). `CommandReader::readCommand` reads **5** bytes from
`/dev/vuc_key`, so the vehicle's real HOME command is the 5-byte
`{0f,01,24,05,01}` shape (commandReceived uses bytes 1..4 only), which sets
SSW(1,0x24,5) and flag=1 by itself — no shim config needed.

This also explains the 0x20 retry failure in this run: the shim's
`configure_ssw` is one-shot, and the next command overwrote the state
(`NAC_HOME_FILTER_STATE … +4=0` at the end), so `cmd=32 flag=0 ret=0`.

## Next discriminating observation (ready for the next slot)

1. Re-run with `NAC_HOME_PROBE` **off** (the leg-1 flag=1 probe is already proven
   twice) so the stock broker command produces exactly **one** dispatch; this
   rules the shim's duplicate flag=1 dispatch in or out as the crash trigger.
2. Capture the fault PC/LR: either preload `libNacCrash.so` into the combined HMI
   (`NAC_RT_CRASH_PRELOAD=1` support in `hmi_preload`, needs an `rt.cpio.gz`
   rebuild) or rebuild the bridge without `NAC_RT_MINIMAL=1`, then read
   `NAC_RT_CRASH sig=11 pc=… lr=…` from the HMI log. That names whether the HMI
   dies in the D-Bus `sgnInputCmdReceived` proxy, in
   `CCarouselHandler::sltInputCommandReceived`, or in `requestShow`.
3. If a single dispatch does not crash the HMI, the counted
   `SIX_HMI_HOME_COUNT` delta + fresh carousel frame is the G2/D3 close.
4. For the firmware-faithful path, replay the 5-byte vehicle command
   `{0f,01,24,05,01}` through `CommandManager::triggerCommand` (stock
   `commandReceived` configures SSW; no `NAC_HOME_SSW` shim) and verify
   `filter_ret cmd=5 flag=1 ret=1` + the same emit/output line.

## Files

- `summary.json` — witness verdict (`open=true`, `home=false`,
  `home_proof=host-focus-only (rejected)`, `home_frame` recorded).
- `console-final.log`, `console-final-end.log` — full console + evidence dump.
- `00-carousel.png`, `01-apps-open.png`, `01-apps-home.png` (+ PPMs).
