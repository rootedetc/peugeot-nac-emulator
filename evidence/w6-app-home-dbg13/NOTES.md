# w6-app-home-dbg12 / dbg13 — app-stall chain narrowed to the master race, then a new abort

**Date:** 2026-11-27 22:00–22:20 CET · **Host:** owner Mac, Homebrew QEMU 11.1.3,
fresh guest guest script rebuilt from the current tree (`prepare_rt.py`), dbg5 env,
snapshot=on. `vehicle_tested=false`, `installable=false`.

Both runs are **no-claim**: no apps PASS, and no HOME verdict (the tile never
opened).

## dbg12 — the app is alive but never shown

Added a real timeout dump to `six_tile_witness.py` (process state, wchan, fds,
D-Bus watch tail). Result:

```
SIX apps APP TIMEOUT pixels=0
pid=6526  comm=InternetApplica  State: S (sleeping)  wchan=poll_schedule_timeout
19 -> /tmp/ovip.uifwk.zones.monitor   (plus QSF db, eventfds, socket)
NAC_W1_BROKER_MASTER_ABSENT wait=30s
NAC_TILE_MASTER_LUC_ENABLE reply=Error ...ServiceUnknown: The name org.ovip.uifwk
    was not provided by any .service files
```

So the app is **not crashed and not blocked**: it created its pbuffer, connected,
and sits in its event loop waiting to be shown. The show never happened because
the stock master (`org.ovip.uifwk`) was not registered yet, and the tile path
fired `sltLUCEnable` exactly once, immediately. Under TCG the master registers
tens of seconds after the carousel is clickable (dbg5's cloud log shows
`master=942` only at t≈80 s), so on a fast host the call races the master and
nothing retries.

Also visible: `home=True` while `open=False` — the known "focus is None counts
as HOME" hole. It did not create a false PASS here (pass requires open), but it
is the same latent hole recorded in STATUS B2.

## dbg13 — wait for the master, then the app aborts

`nac-tile-apps.sh` now waits for `org.ovip.uifwk` (bounded,
`NAC_TILE_MASTER_WAIT_SECS`, default 240 s) before `sltLUCEnable`. Result:

```
SIX apps APP DIED pixels=0   connected: true
NAC_TILE_APP_LAUNCH tile=apps pid=4283 port=5560 bin=/usr/bin/ovip/Conn/InternetApplication
NAC_TILE_LUC_SET_APP tile=apps unit=ovip-sys-conn-internet-app.service
NAC_TILE_APP_EXIT tile=apps rc=134      (SIGABRT, three attempts)
NAC_TILE_APP_DIED tile=apps bus=com.ovip.hmi.internet.InternetDataService
```

The stream connected this time (so the wait did its job), and the app then
aborted right after the LUC set-app step. The next blocker is therefore the
`NAC_TILE_LUC_SET_APP` → app-init path, not the master race.

## Next step

Triage the SIGABRT after `NAC_TILE_LUC_SET_APP`: capture the app's stderr (is it
`apps.log`? the dump was empty), take a guest core, or bisect the injected LUC
context fields. Nothing here is a HOME result — no click reached the guest in
either run.
