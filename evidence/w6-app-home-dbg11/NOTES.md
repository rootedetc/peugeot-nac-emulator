# w6-app-home-dbg11 — TOOLING ABORT, no-claim (witness raised on its own diagnostic string)

**Date:** 2026-11-27 · **Host:** owner Mac, QEMU 11.1.3, snapshot=on.

The run aborted immediately after the tile click because the diagnostic command
I had just added to `six_tile_witness.py` mis-built its shell string
(`ValueError: stray % ...`). Nothing was measured: no app frame, no timeout,
no HOME click. The witness was fixed (plain f-strings, no `%` formatting) and
the run was repeated as dbg12.

Kept only so the gap in the sequence is not mistaken for a missing result.
Honesty: `vehicle_tested=false`, `installable=false`; snapshot=on; no QEMU left.
