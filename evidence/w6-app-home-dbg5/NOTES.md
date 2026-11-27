# w6-app-home-dbg5 — B2 reproduced cleanly on a quiet-kernel host: open=true home=false

**Date:** 2026-11-27 ~11:15 UTC · **Host:** 5-vCPU Debian-13 sandbox, QEMU 7.2.22 (/tmp/q), `NAC_RT_SMP=4 NAC_RT_QUIET_KERNEL=1 NAC_RT_DBUS_WATCH=1`, snapshot=on.
**vehicle_tested=false, installable=false.**

## Command (exact)

```sh
NAC_RT_QUIET_KERNEL=1 NAC_RT_SYSTEMD_SHIM=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 \
NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_HMI_LUC=1 NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 \
NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_RT_TILE_LUC_SET_APP=1 NAC_RT_DBUS_WATCH=1 \
NAC_RT_DBUS_WATCH_SECS=2400 NAC_RT_DBUS_TRACE=0 NAC_RT_SMP=4 \
SIX_TILES=apps SIX_EVIDENCE=evidence/w6-app-home-dbg5 SIX_APP_WAIT=420 SIX_DEADLINE=2000 \
SIX_TILE_RETRIES=1 SIX_DIAG=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

## Observed (summary.json, console-final.log)

```
SIX apps open pixels=4316 connected=true connected_frame=true launched=true
SIX apps HOME click queued=False focus=apps
SIX apps HOME retry click=(120,150) focus=apps
SIX apps home=False open=True
SIX SUMMARY {"apps": {... "home": false, "open": true, "pixels": 4316 ...}}
```

- Clean repro of dbg1 (open=true home=false) with a quiet console — the app
  stream connected and rendered (4316 px > 2000) this time; dbg4's stall was
  host contention, not mechanism.
- The witness's SIX_WATCH grep of `/tmp/nac-dbus-watch.log` was EMPTY: the
  watcher's stdout was stdio-buffered, so nothing had flushed mid-run. Fixed
  after this run: `nac_dbus_watch.c` now sets unbuffered stdout + fflush per
  line (dbg6 re-runs with the fix to capture the screenmanagerserver
  requestShow/sgnFocus* traffic around the HOME click — the B2 observables).
- HOME clicks: sidebar (120,360) `queued=False`, retry (120,150) also leaves
  `focus=apps` — the real focus/HOME path after a LUC app is still the open B2.
