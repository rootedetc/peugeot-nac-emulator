# w6-app-pass-1 — Apps full-PASS attempt (HOME retry): boot stalled, no result

Same lane as `w6-app-lucshow-6` plus the witness HOME-retry (click the stock
sidebar HOME icon) and `sgnShowMainScreen` capture. The app launched and the
LUC-context call ran (`NAC_TILE_APP_LAUNCH …`, `NAC_TILE_LUC_SET_APP …`), but
the guest console stopped producing output for the whole app-wait window
(console frozen at 1822 lines, no REGREPLY/DLT tail) and the witness never saw
a frame. Killed for hygiene; no pass/fail claim is made for this run.

The Apps tile **open** result stands from `w6-app-lucshow-6` (pixels 4316,
connected frame). This run is an infrastructure stall (TCG/console), not a
regression: the same guest script works in the previous boot. Retry next cycle.

vehicle_tested=false, installable=false.
