# apps-rct-fix-1 — the apps-tile SIGABRT was a missing RCT fixture; the stream-connect gap is the real remaining blocker

**Date:** 2026-11-27 22:59–23:11 CET · **Host:** owner Mac, QEMU via
`tools/qemu_gate.sh` (gate acquired, released; no QEMU left running),
snapshot=on. `vehicle_tested=false`, `installable=false`.

**NO-CLAIM:** not an apps PASS. `open=false`. This run is a bisect that
removes the previous stated blocker and names the next one.

## Single-variable change vs `w6-app-home-dbg13`

Same lane and env as dbg13, plus **`NAC_RT_SEED_RCT=1`** (and
`NAC_RT_CRASH_PRELOAD=1` for diagnostics). Nothing else changed.

## Result — the abort is GONE

```
NAC_RCT_SEED units=ovip-sys-hmi-uifwkmasterprocess node-state-manager
   node-startup-controller ovip-sys-conn-internet-app ovip-sys-hmi-settings-app
   ovip-sys-radio-app
NAC_RT_COMBINED_CAROUSEL_READY
NAC_TILE_APP_LAUNCH tile=apps pid=3598 port=5560
NAC_TILE_APP_BROKER bus=com.ovip.hmi.internet.InternetDataService
NAC_TILE_APP_RECLICK_REQUIRED tile=apps reason=no_shm_helper
NAC_TILE_MASTER_WAIT tile=apps wait=0s limit=240s
NAC_TILE_MASTER_LUC_ENABLE reply=method return sender=:1.44 -> dest=:1.134
NAC_TILE_APP_SHOW_SENT tile=apps
```

No `NAC_TILE_APP_EXIT tile=apps rc=134`, no `NAC_RT_CRASH` line anywhere in
the console. dbg13's SIGABRT does **not** reproduce once the per-app RCT
exists, and the stock master then issued the LUC method-return **and** sent
the show.

**Conclusion:** the dbg13 abort was caused by the missing factory-persistence
RCT fixture (`NAC_RT_SEED_RCT`), not by the LUC-context injection. dbg13 ran
without it; `w6-app-lucshow-6` (which opened, pixels=4316) ran with it. The
board's "next and only apps blocker" was a configuration regression.

## What still fails

```
SIX apps click=(1352,360) queued=True
SIX apps APP TIMEOUT pixels=0 {'nonblack': 464640, ...}
SIX apps retry #1  →  APP TIMEOUT again
SIX apps home=True open=False
    errors=['app timeout pixels=0', 'no stream connect marker']
SIX SUMMARY {"apps": {"connected": false, "connected_frame": false,
                      "open": false, "home": true, "pixels": 0, ...}}
```

The frame never leaves the carousel — all three PNGs
(`00-carousel.png`, `01-apps-timeout.png`, `01-apps-home.png`) are byte-identical
in size (253259 B), so `pixels=0` is real, not a capture fault.

Two concrete sub-facts, both new:

1. **`NAC_TILE_APP_RECLICK_REQUIRED tile=apps reason=no_shm_helper`** — the tile
   router regards the SHM helper as absent for this show and demands a re-click.
   This is the first observed instance of that path and is a good candidate for
   why the show does not stick.
2. **`connected: false` / `no stream connect marker`** — InternetApplication
   never opened its video stream on port 5560, so there is nothing to capture
   even though the master believes it sent the show.

The guest console then fills with `INFO: rcu_preempt detected stalls on
CPUs/tasks: { 3}` / `{ 2}` and task dumps for `swapper/2`/`swapper/3`, i.e. the
guest is wedged after the show attempt. `REGREPLY_TICK` keeps ticking and
`answered=5` of `seen=9`, so the reply helper is only partly satisfied.

## Latent false-PASS hole confirmed live

`home=true` while `open=false`. The verdict treats the missing focus before any
app takes focus as a HOME return. STATUS B2 already warns about this; this run
is a real instance. The verdict must require an accepted click **and** an
observed app focus before `home` can be true.

## Next steps (in order)

1. Why no stream connect: the app is launched with its output to
   `/tmp/nac-tile-apps/apps.log` **inside the guest**. That path was never
   collected into evidence (the dir has no `apps.log`). Re-run and fetch it —
   note `send_cmd` writes a **single-slot** `extra.cmd` and the serial console is
   lossy, so a fetch can be silently dropped; re-issue until the
   `SIX_LOG_END_apps` marker is observed.
2. Chase `no_shm_helper` in the tile router for the apps tile and compare with
   `w6-app-lucshow-6`, where the same show did connect and render.
3. Tighten the `home` verdict before any apps PASS is claimed.

## Files

- `console-final-end.log`, `00-carousel.png/.ppm`,
  `01-apps-timeout.png/.ppm`, `01-apps-home.png/.ppm`
- Run dir (ephemeral): `/tmp/nac-visible-b0bsuq5b`
