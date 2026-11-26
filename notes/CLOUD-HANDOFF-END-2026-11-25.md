> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# Cloud session handoff — end of sandbox takeover (main @ see git log)

Owner continues locally. Everything below is committed and pushed to
`origin/main`. `vehicle_tested=false`, `installable=false` everywhere; no
on-car or flashable claims are made anywhere in this work.

## What this session fixed (root causes, all verified live in-guest)

1. **Boot stall / "bus wedge" was `NAC_RT_SMP=1`.** With `NAC_RT_SMP=4`
   (board-rt.dtb declares cpu@0..3, so legitimate) the diagnostic lane reaches
   `NAC_RT_MASTER_READY_FOR_COMBINED` + `NAC_RT_COMBINED_CAROUSEL_READY` in
   ~60–105 s. Bench data: `notes/BOOT-SPEED-2026-11-25.md`,
   `evidence/boot-bench/` (issue #1).
2. **No NACF stream was the emulated FEC PHY reporting NO-CARRIER under TCG**
   (MDIO read timeouts), so `connect(10.0.2.2:5555)` failed silently.
   Fixed: `rt-start.sh` waits for `/sys/class/net/eth0/carrier` (link
   re-cycle every 10 polls) and prints `NAC_RT_NET_CARRIER=`;
   `nac_stream_bridge.c` logs `NAC_RT_STREAM_CONNECT_FAIL errno=`, the input
   thread connects when idle and re-sends `cached_frame`, and `recv<=0`
   `shutdown()`s the dead fd so the stream self-heals. Proof:
   `evidence/cloud-20261125-settings5` (probes P6–PD: carrier 0→1 after link
   cycle, `nc` rc=0, TIME_WAIT sockets to 10.0.2.2:5555).
3. **Serial-console flooding dropped extra.cmd deliveries.** Fixed with
   `NAC_RT_QUIET_KERNEL=1` (drops `ignore_loglevel`; userspace `NAC_*` markers
   unaffected — stock6 console has 0 rcu-stall lines) and
   `NAC_RT_MOCK_VERBOSE=1` gating of the mock-vehicle clock lines.
4. **Witness robustness** (`tools/six_tile_witness.py`, `rt_viewer.py`,
   `nac_tile_router.py`): wait for `server.can_queue()` before clicks, per-tile
   launch re-issue every 30 s, per-tile retry (`SIX_TILE_RETRIES`), stream
   frames count as `connected`, host-only sidebar HOME (logged `host-only`),
   finish dump tails `/tmp/nac-combined-hmi.log`.

## Tile PASS tally in-sandbox (all `SIX DONE pass=True` / clean criteria)

| tile | evidence | pixels | notes |
|---|---|---|---|
| settings | `evidence/cloud-20261125-settings7` | 33,786 (= owner guard-settings) | stream 5555 connected, HOME return |
| media | `evidence/cloud-20261125-mpd` | 10,712 | flake: sometimes aborts rc=134 pre-swap (see below) |
| phone | `evidence/cloud-20261125-mpd3` | 11,904 | errors=[] |
| drive | — | — | owner has `evidence/guard-drive` 22,428 px; sandbox app aborts |
| apps | — | — | P0-B, see below |
| nav | — | — | P0-B, see below |

Known flake: MediaApp/DriveApplication intermittently `Aborted` (rc=134)
right after `NAC_QT_NATIVE_INTERFACE_FALLBACK`, before the first
`eglSwapBuffers` — timing-dependent under TCG, not deterministic
(media passed in mpd, aborted 3/3 in mpd3 with identical code). Retry usually
works; a root-cause (Qt platform-init race) is still open.

## Open leads (in priority order)

1. **P0-B apps/nav (linchpin).** Master owns `org.ovip.uifwk` +
   `org.ovip.uifwk.screenmanagerserver` under smp4, but introspects to only
   `/Public` + `/shutdownclient`; `/com/ovip/afw/HmiAfwk/*` is
   `UnknownObject` even after the full broker sequence (RE-HMIAFKW §6) — all
   calls `SENT` ok, no `/com` child appears. InternetApplication is alive
   (`poll_schedule_timeout`, owns `com.ovip.hmi.internet.InternetDataService`)
   but registers **0 slots** in `shm.screens.uifwk.ovip` (838,560 B, 1000
   slots, 728 stride, keyfile `qipc_sharedmemory_shmscreensuifwkovipb442...`)
   and never swaps. Per RE-REGDONE §0 the app-side show trigger is
   `sgnShowMainScreen(s,u)` on the **app's own bus at /Public/Broker** ←
   `ClientBroker::notifyShowMainScreen` ← `HMIMaster::startLUCApp` /
   `ScreenManager requestShow`. Next probe ready to run:
   `tools/apps_show_probe.py` (sends broker-signal variants + `requestShow(0..15)`
   sweep, watches slots + stream). Evidence: `evidence/cloud-20261125-apps1`,
   `evidence/cloud-20261125-dan`.
2. **P0-C stock lane clock/temp PNG.** `stock6` (smp4) reached Multi-User +
   NAC target but master not owned within the 300 s report wait;
   `stock7` (smp1, `--timeout 9000`, quiet kernel) reached Multi-User + NAC
   target and was in the report phase when the sandbox session ended —
   partial console in `evidence/cloud-20261125-stock7` (no verdict yet).
   Rerun: `. /workspace/nac-env.sh && NAC_RT_QUIET_KERNEL=1 NAC_FULLOS_QUIET=1
   python3 tools/stock_full_boot.py --with-display --skip-build --timeout 9000
   --frame-wait 300 --evidence evidence/<new>`. Acceptance: PNG with real
   clock/temperature text via StatusLineSharedMemory
   (`shared.hmicommon.syshmi.ovip`, 3213 B, 357-byte records) /
   `libNacStatuslineForce.so`.
3. **Drive tile in sandbox** — rerun `SIX_TILES=drive SIX_TILE_RETRIES=2`.

## Exact commands to continue (sandbox or local Mac)

```sh
cd peugeot-nac-emulator && git pull
# diagnostic lane, one gated QEMU at a time (sandbox):
NAC_RT_SMP=4 NAC_RT_QUIET_KERNEL=1 NAC_RT_DBUS_TRACE=0 NAC_RT_DLT=0 NAC_RT_HMI_TAIL=0 \
  SIX_TILES=apps,nav,drive SIX_TILE_RETRIES=2 SIX_APP_WAIT=420 SIX_DEADLINE=7200 \
  SIX_EVIDENCE=evidence/<label> sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
# focused apps/nav show-path probe:
NAC_RT_SMP=4 NAC_RT_QUIET_KERNEL=1 SIX_EVIDENCE=evidence/<label> PROBE_TILE=apps \
  sh tools/qemu_gate.sh python3 -u tools/apps_show_probe.py
# stock lane:
NAC_RT_QUIET_KERNEL=1 NAC_FULLOS_QUIET=1 python3 tools/stock_full_boot.py \
  --with-display --skip-build --timeout 9000 --frame-wait 300 --evidence evidence/<label>
```

In the sandbox, gated runs were launched detached so tool timeouts don't kill
them: `setsid nohup sh /workspace/run-gated.sh /tmp/<log> <cmd>` with env from
`/workspace/nac-env.sh` (NAC_QEMU wrapper). After each run, kill leftover
`python3 tools/six_tile_witness.py` + `qemu-system-arm` and clear
`/tmp/nac-qemu-gate.lock` + `emulator-rt/images/.qemu-rt.lock` if stale.

## Issue tracker

#1 boot speed (answered: smp4 + carrier fix), #2 P0-C stock/clock-temp,
#3 P0-A master publish RE, #4 P0-B apps/nav — all have lead updates with the
live-probe data above.
