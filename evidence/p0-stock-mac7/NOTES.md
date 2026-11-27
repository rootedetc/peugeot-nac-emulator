# p0-stock-mac7 — P0 acceptance: stock lane PASS, 0 failed units, master up

**Date:** 2026-11-27 21:37 CET · **Host:** owner Mac, Apple M-series, 10 vCPU /
24 GiB, macOS 27.0.1, Homebrew QEMU 11.1.3, `-M sabrelite` TCG, snapshot=on.
**Lane:** `NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 python3 tools/stock_full_boot.py
--with-display --timeout 2400`

## Verdict

- result: **PASS** (82 s to `report-done+frame`)
- **failed units: 0** (`failed-units.txt` is empty)
- `org.ovip.uifwk` owned=1, `org.ovip.uifwk.hmilc` owned=1
- `UIFwkMasterProcess` running (pid recorded in the summary)
- HMI stream connected, 4 real 1920x720 frames, both sidebars attach
- `NAC_FULLOS_BROKER_DONE` — the two genuine WHD status-line groups were
  delivered (`SETTINGS_0001_Group_TimeLogic_WHD.qml`,
  `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`)

These are real frames from the shipped binaries. The centre status-line *text* is
still not visible in the frame — that is the separate, known B4 window/attach
issue, not a regression here.

## Why the earlier runs in this session failed (fix chain, all committed)

Run `p0-stock-mac1` (PARTIAL, 3 failed units, 0 frames, master down) started a
chain of four real defects, none of which was "host contention":

1. **Committed helper binaries were the `NAC_RT_MINIMAL` build.** Commit
   `02f5fe3` rebuilt the guest helpers with `NAC_RT_MINIMAL=1` in the
   environment, and `tools/prepare_rt.py:build_bridge()` writes its output
   straight over the tracked `emulator-rt/guest/libNacStreamBridge.so`. The
   tracked binary became the minimal variant (86 304 B) — it compiles out the
   in-guest crash reporter (`nac_stream_bridge.c:64-114`) and no longer matched
   a clean rebuild of the same sources (the full build is 88 016 B,
   `d24771fa…`, byte-identical to the pre-session known-good). Restored
   (`f244116`); `build_bridge()` now sends minimal builds to
   `emulator-rt/build/*.minimal.so` and never touches a tracked path
   (`6c8af3a`). Runs mac1→mac2: frames 0 → 6, stream connected false → true.
2. **Our systemd drop-ins never applied.** Every overlay drop-in was named
   `90-nac-qemu.conf`; systemd merges drop-ins in lexical order and the stock
   `restrict.conf` (a letter) sorts *after* `90-` (a digit), so the stock
   `WatchdogSec=30s` / `TimeoutSec=50s` (master) and `TimeoutSec=100s`
   (application-framework) silently overrode our 1800 s/3600 s allowances. The
   master was killed ~50 s into start-up. Renamed all 13 to
   `zz-nac-qemu.conf`. Run mac4: master running, PASS, but 2 failed units.
3. **Broker waited too briefly for the master.** `broker.sh` hard-capped its
   master/HMI waits at 60 s/90 s (the unit's `NAC_FULLOS_BROKER_SECS=90` only
   bounded the later refresh loop), so on a slow TCG boot it gave up just as the
   master became usable. Waits are now `NAC_FULLOS_BROKER_{MASTER,HMI}_SECS`
   (240 s). Run mac5: broker delivered both groups; 1 failed unit.
4. **The refresh loop hung the unit after successful delivery.** Its per-tick
   introspection + SHM calls can block for minutes under TCG, so `nac-broker`
   hit its start timeout *after* the groups were already delivered. SHM/D-Bus
   helper calls are now bounded (`/usr/bin/timeout 20/30`) and the refresh loop
   is opt-in (`NAC_FULLOS_BROKER_REFRESH_SECS`, default 0). Run mac7: 0 failed
   units.

Runs `p0-stock-mac1` (3 failed), `-mac2` (2), `-mac3` (2, display=0) are kept as
labelled PARTIAL evidence; nothing was deleted or reinterpreted as a pass.

Honesty: `vehicle_tested=false`, `installable=false`; snapshot=on; no firmware,
NAND/eMMC or shipped-binary bytes written; QEMU terminated by the harness.
