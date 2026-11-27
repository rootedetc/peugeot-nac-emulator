# w6-app-home-dbg10 — STALL, no-claim (apps app never swaps a frame)

**Date:** 2026-11-27 21:41 CET · **Host:** owner Mac, Homebrew QEMU 11.1.3,
fresh guest guest script rebuilt from the current tree (`prepare_rt.py`, 21:40), same
env as dbg5 (`NAC_RT_QUIET_KERNEL=1 … NAC_W1_ONCE=1 NAC_RT_DBUS_WATCH=1`),
snapshot=on.

**Result: no claim — the app never opened.** Its own log stops right after the
EGL surface is created:

```
NAC_RT_BRIDGE_LOADED
NAC_RT_HOOK_eglCreateWindowSurface
NAC_RT_PBUFFER_CALL=1920x720 screen=0
NAC_RT_PBUFFER_CREATED=1920x720 screen=0
NAC_QT_NATIVE_INTERFACE_FALLBACK
<empty — no swap, no frame, no exit line>
```

so the witness timed out at the app stage (`01-apps-timeout.png`) and was
stopped by hand instead of burning the 2000 s deadline. `00-carousel.png` is the
real carousel.

The identical signature appeared in dbg9, which ran the **older (Nov 26)**
guest script — so this is not guest script staleness, and it is not the HOME path: no
click was ever delivered. It is a reproducible app-stall after pbuffer creation
on this host (the cloud host opened the same tile in dbg5/dbg7, so a
timing-sensitive race in the launch path is the leading hypothesis — cf. the W1
descriptor-type race and `NAC_W1_ONCE`).

Honesty: `vehicle_tested=false`, `installable=false`; snapshot=on; QEMU
terminated (none left running).
