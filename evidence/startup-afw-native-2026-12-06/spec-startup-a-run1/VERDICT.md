# Startup variant A — AFW-native default contract: PASS for one boot

2026-12-06, owner Mac (24 GiB / 10 cores), QEMU 11.1.4, gated slot 1,
`NAC_QEMU_SLOTS=10 NAC_QEMU_MAX_HOST_SLOTS=9`, `NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=0`, `NAC_RT_AEC_DEBUG=0`, `NAC_RT_AFW_NATIVE=1`,
`NAC_MASTER_OWN_WAIT_SECS=180`. Branch `zeron/orch-spec-startup-a` at
`4716761` (contains the merged AFW init contract `f3665a8`). Rebuilt runtime:
`libNacAfwInit.so` sha256
`d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`,
`rt.cpio.gz` sha256
`db05ab86190755c27e7b714659e33abd8c2441bf48763a93e39d4f7c70c5523f`.

Observed in `guest-console.log` / `probe.json`:

```
NAC_RT_AFW_NATIVE_ENABLED
NAC_AFW_INIT_BEGIN trigger=constructor mode=default
... all eight NAC_AFW_INIT_LIB i=1..8/8 paths loaded
NAC_AFW_INIT_DLOPEN_OK count = 10 (8 ctor + hooks), zero DLOPEN_FAIL
NAC_AFW_INIT_END trigger=constructor libs=8
NAC_MASTER_WAIT owned=1 wait=27s attempt=1 pid=829 comm=UIFwkMasterProc
probe.json master_owned_attempt1 = true
```

No `34f49eac` and no `NAC_RT_CRASH` line appears. ApplicationFwkCore and
UIFwkMasterProcess are both alive in the master watch. Gate slot released; no
QEMU remains.

**Scope:** this is one successful boot with the corrected initializer
contract, not a statistical reliability claim and not a HOME/nav verdict.
Repeat count so far: 1/1 owned under this configuration. Next: repeat the
same variant and run the contrast variant (AFW native off) to estimate the
no-master rate.
`vehicle_tested=false`; `installable=false`.
