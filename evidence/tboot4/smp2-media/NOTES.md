# tboot4/smp2-media — SMP=2 interactive Media-tile attempt: NO-CLAIM for app launch

**Date:** 2026-11-28 · **Host:** owner Mac, Homebrew QEMU 11.1.3, `snapshot=on` ·
**Gate:** free at start (the apps lane had released it); witness self-gates via
`run_visible_emu`. QEMU pid 38915 was terminated by the lead after the run
(sat at a shell prompt); gate released. `vehicle_tested=false`,
`installable=false`.

**Command:** `SIX_TILES=media SIX_EVIDENCE=evidence/tboot4/smp2-media
SIX_DEADLINE=1200 NAC_RT_SMP=2 NAC_RT_MEM=1G python3 -u
tools/six_tile_witness.py` — i.e. the six-tile witness's own fixture env
(`NAC_RT_SEED_RCT=1`, `NAC_RT_TILE_LUC_SET_APP=1`, `NAC_RT_DBUS_WATCH=1`,
`NAC_W1_ONCE=1`) plus SMP 2 / 1 GiB. Files: `witness.log`, `console.log`,
`00-carousel.{png,ppm}`, `01-media-timeout.{png,ppm}`.

## Measured result

- Boot at SMP 2 was fine: carousel ready, HMI stream on 5555, sidebars
  168,267 left / 167,624 right nonblack — identical to the q-pair
  (`00-carousel.png`, sha256 639cd83d…).
- Tile click **queued and accepted**: witness `SIX media click=(568,120)
  queued=True`; host router `NAC_TILE_ROUTER tile=media app=MediaApp
  port=5556 focus=media`; guest `NAC_TILE_ROUTER_QUEUED tile=media seq=1`.
- Tile launcher **started**: `NAC_TILE_APP_LAUNCH tile=media pid=3853
  port=5556 bin=/usr/bin/ovip/Media/MediaApp` (console.log). The click/route
  path is therefore **not** the failure.
- The app **aborted before any frame**: after `NAC_RT_STREAM_CONNECTED=
  10.0.2.2:5556` the console shows `Aborted` then `NAC_TILE_APP_EXIT
  tile=media rc=134` (SIGABRT) — on **both** the initial click and retry #1.
  The dumped media app log (`SIX_LOG_media`) shows it cycling
  `com.contiautomotive.Multimedia.AudioManager` `GetListSystemProperties` /
  `GetListMainSources` and `com.contiautomotive.Ovip.Audio.IAudioConfig`
  `sltGetConfigValue` calls around the abort.
- Witness verdict: `SIX media APP TIMEOUT pixels=0` — no frame ever arrived on
  5556; the scored frame was the 1920×720 HMI carousel
  (`01-media-timeout.png`). No HOME proof: no `NAC_TILE_HOME`, no
  `home_proof`, no summary.json (run ended at the lead's kill).
- **No RCU stall**: zero `rcu_sched` stall lines in console.log (only the
  boot-time RCU init lines). `NAC_TILE_APP_TIMEOUT` never printed.

## Comparison with the known-good Media run

`evidence/r25` (2026-11-24, `pass=true`, media `open=true home=true
pixels=10712`, plain interactive env — no SEED_RCT/TILE_LUC_SET_APP/
DBUS_WATCH/W1_ONCE, default SMP/MEM): console shows `NAC_TILE_APP_LAUNCH
tile=media pid=2586 port=5556`, two `NAC_RT_STREAM_CONNECTED=10.0.2.2:5556`,
and `NAC_TILE_APP_KILLED tile=media pid=2586` at HOME — the app ran until
HOME, no abort.

## Diagnosis (decision tree)

The launcher started ⇒ not a click/route issue. The app died with SIGABRT
(rc=134) after connecting its stream and before its first swap, on both
attempts, with no RCU stall. One run cannot separate SMP=2/TCG timing from
the extra witness fixtures present here but absent in r25; that needs a
controlled rerun (gated on the lead's go-ahead — no new QEMU was started for
this diagnosis). **Conclusion: SMP=2 is not proven as an interactive
default.** The boot-speed numbers (54.7 / 58.9 s zero-wait, commit a2c8888)
stand; interactivity at SMP=2 is unproven by this run (no app frame, no
HOME). The seed-units list carries no Media unit
(`ovip-sys-hmi-uifwkmasterprocess node-state-manager node-startup-controller
ovip-sys-conn-internet-app ovip-sys-hmi-settings-app ovip-sys-radio-app`), so
this abort is not the documented apps-RCT SIGABRT (apps-rct-fix-1) — r25
passed without any seed.
