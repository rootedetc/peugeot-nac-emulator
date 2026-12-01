# data-2026-12-01 / f3-media-run7 — NO-CLAIM (stopped; stale interpreter again)

**Lane:** `f3-media-b9` · Slot 1 · `NAC_RT_STREAM_PARK=0`

Entry accepted on attempt 1, but the export confirmations again covered only
`NAC_RT_DLT` and `NAC_RT_TILE_LUC_SET_APP`, so this boot also ran a stale
`tools/qemu_rt3.py`. It was stopped deliberately once the real root cause was
found (see below) rather than left to burn the slot.

**What ended this line of investigation:** `NAC_TILE_MMS_MODE` was never
forwarded to the guest at all — it was in neither of `qemu_rt3.py`'s two literal
passthrough lists. The "swallowed head" reading was a red herring for THIS knob;
the export line genuinely never contained it. Fixed in `64c38aa`; the first run
with the knob actually reaching the guest is run8.

No provider result.

`vehicle_tested=false`, `installable=false`.
