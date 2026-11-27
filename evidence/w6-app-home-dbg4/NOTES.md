# w6-app-home-dbg4 — apps tile on the vibe-sandbox cold host: STALL, no-claim

**Date:** 2026-11-27 ~08:33–08:47 UTC · **Host:** 5-vCPU Debian-13 sandbox (shared,
contended — QEMU ~36–46 %CPU, load avg 0.25), QEMU 7.2.22 (bookworm debs in
`/tmp/q`), prebuilt release initrd, `NAC_RT_SMP=4`, snapshot=on.
**vehicle_tested=false, installable=false.**

## Command (exact)

```sh
export NAC_QEMU=/tmp/q/usr/bin/qemu-system-arm
export LD_LIBRARY_PATH=/tmp/q/usr/lib/x86_64-linux-gnu:/tmp/q/lib/x86_64-linux-gnu
NAC_RT_SYSTEMD_SHIM=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 NAC_RT_FAKE_UNITS=1 \
NAC_RT_SEED_HMI_LUC=1 NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_W1_BROKER_HOOK=1 \
NAC_W1_ONCE=1 NAC_RT_TILE_LUC_SET_APP=1 NAC_RT_DBUS_WATCH=1 NAC_RT_DBUS_WATCH_SECS=1200 \
NAC_RT_DBUS_TRACE=0 NAC_RT_SMP=4 \
SIX_TILES=apps SIX_EVIDENCE=evidence/w6-app-home-dbg4 SIX_APP_WAIT=300 \
SIX_DEADLINE=1500 SIX_TILE_RETRIES=1 SIX_DIAG=1 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

## Observed (console-final.log, summary.json)

```
SIX carousel ready
NAC_TILE_ROUTER tile=apps app=InternetApplication port=5560 focus=apps
SIX apps click=(1352,360) queued=True
NAC_TILE_APP_LAUNCH tile=apps pid=2745 port=5560 bin=/usr/bin/ovip/Conn/InternetApplication
NAC_TILE_APP_NO_BUS tile=apps
NAC_TILE_APP_SHOW_SENT tile=apps
SIX apps APP TIMEOUT pixels=0   (after SIX_APP_WAIT=300 s wall; retry #1 same)
NAC_TILE_HOME via=sidebar
SIX apps HOME retry click=(120,150) focus=hmi
SIX apps home=True open=False errors=['app timeout pixels=0', 'no stream connect marker']
NAC_TILE_APP_KILLED tile=apps pid=2745
```

The InternetApplication process was alive (`ps`: pid 2745, 268m, S) but never
registered on the bus / connected its stream within the wait — the known
witness stall trap, here on a CPU-contended (not long-warm) sandbox. The
screenmanagerserver capture did not land. **Labelled no-claim: not counted as
pass or fail** for T-APPS-1; the mechanism PASS from `w6-app-lucshow-6` and the
`open=true home=false` repro `w6-app-home-dbg1` stand.

Note: `NAC_TILE_HOME via=sidebar` → `focus=hmi` worked in this run, but only
after the app was killed, so it does not speak to B2 (HOME while a LUC app is
foreground).
