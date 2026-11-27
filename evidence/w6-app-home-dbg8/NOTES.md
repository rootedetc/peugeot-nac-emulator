# w6-app-home-dbg8 — STALL, no-claim (host contention)

**Date:** 2026-11-27 · **Lane:** apps tile, `six_tile_witness.py` with the
post-HOME D-Bus watch dump (commit 3b0d261) armed for the first time.

**Result: no claim.** The run stalled on the contended sandbox (same trap as
dbg2/dbg3/dbg4/dbg6): the app tile launched but its stream never connected
within `SIX_APP_WAIT`, so the HOME stage — and with it the `SIX_WATCH_HOME`
capture this run existed to collect — was never reached. The frames in this
directory are the stall state, not a PASS or a FAIL of the apps tile.

The post-HOME capture has therefore **never run successfully**; one clean
(cold/settled host, `NAC_RT_QUIET_KERNEL=1`) run is still needed.

Honesty: `vehicle_tested=false`, `installable=false`; snapshot=on; QEMU
terminated by the witness, none left running.

**Corrected context (local audit, 2026-11-27):** in the clean repros
(dbg5/dbg7) the HOME click is rejected host-side (`queued=False`) and dropped
by `tools/nac_tile_router.py:121-130`, so the guest never receives it. A clean
dbg8-style run will show that rejection again unless input delivery to a
focused LUC app is fixed first — see `notes/STATUS-2026-11-27.md` B2.
