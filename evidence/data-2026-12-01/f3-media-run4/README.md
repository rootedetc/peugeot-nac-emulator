# data-2026-12-01 / f3-media-run4 — NO-CLAIM (entry refused; guard worked)

**Lane:** `f3-media-b9` · Slot 1 · `NAC_RT_STREAM_PARK=0`

The export-confirmation added in `e046bdf` rejected the preamble on all three
attempts:

```
guest entry: attempt 1/3: diag export NAC_RT_TILE_LUC_SET_APP did not take effect in the guest
guest entry: attempt 2/3: ... (same)
guest entry: attempt 3/3: ... (same)
guest entry: guest entry did not reach the guest after 3 attempts
```

**This was the guard being right about the concept and wrong about the shape.**
The console shows the export *did* execute:

```
/ # echo NAC_DIAG_EXPORT_OK_NAC_RT_TILE_LUC_SET_APP="${NAC_RT_TILE_LUC_SET_APP}"
NAC_DIAG_EXPORT_OK_NAC_RT_TILE_LUC_SET_APP=1
```

busybox ash drops the surrounding quotes, so the checker's quoted-value pattern
never matched a successful export. Fixed in `4cf53bc` (match the bare value).

Nothing about the Media provider was measured: no userspace beyond the
initramfs shell ran.

`vehicle_tested=false`, `installable=false`.
