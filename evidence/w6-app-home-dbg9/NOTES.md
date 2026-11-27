# w6-app-home-dbg9 — STALL/DEATH, no-claim (the apps app aborted in-guest)

**Date:** 2026-11-27 21:10 CET · **Host:** owner Mac, Homebrew QEMU 11.1.3,
`NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 NAC_RT_QUIET_KERNEL=1 NAC_RT_DBUS_WATCH=1`,
`NAC_W1_ONCE=1`, snapshot=on. First run with the host input-recovery fix
(`aa140a4`).

**Result: no claim — the tile never opened.** The app launched and then aborted
before its first frame:

```
NAC_RT_HOOK_eglCreateWindowSurface
NAC_RT_PBUFFER_CALL=1920x720 screen=0
NAC_RT_PBUFFER_CREATED=1920x720 screen=0
NAC_QT_NATIVE_INTERFACE_FALLBACK
Aborted
NAC_TILE_APP_EXIT tile=apps rc=134
```

so the witness timed out at the app stage and began its retry loop; the run was
stopped by hand rather than burning the 2000 s deadline. `00-carousel.png` is
the real carousel; `01-apps-timeout.png` is the stall state, not an app frame.
No HOME click was ever attempted, so this run says nothing about the B2 fix.

Next: one clean run where the app survives to its frame (dbg5/dbg7 conditions).
A single abort at `NAC_QT_NATIVE_INTERFACE_FALLBACK` is the known TCG app-death
flake, not a HOME-path result.

Honesty: `vehicle_tested=false`, `installable=false`; snapshot=on; QEMU
terminated (no QEMU left running).
