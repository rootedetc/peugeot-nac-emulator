# data-2026-12-01 / f3-media-run6 — NO-CLAIM (stale interpreter; fix not exercised)

**Lane:** `f3-media-b9` · Slot 1 · `NAC_RT_STREAM_PARK=0`

The entry was accepted on attempt 1 and only two export names were confirmed
(`NAC_RT_DLT`, `NAC_RT_TILE_LUC_SET_APP`) — not `NAC_TILE_MMS_MODE`. The current
source provably issues three probes (verified offline), so this boot ran a
**stale copy** of `tools/qemu_rt3.py`: the file was rewritten at 21:45:43 while
the interpreter had already started. The evidence therefore says nothing about
the every-name fix (`9ec3cdc`); it only re-confirms the run3 datum.

No provider result. Superseded by run8.

`vehicle_tested=false`, `installable=false`.
