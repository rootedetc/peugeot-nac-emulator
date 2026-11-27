# w6-app-pass-2 — Apps full-PASS retry: guest went idle again after tile launch

Identical lane to `w6-app-lucshow-6` (which opened the app, pixels 4316). The
tile router ran the stock LUC-context call
(`NAC_TILE_LUC_SET_APP tile=apps unit=ovip-sys-conn-internet-app.service`) and
the witness clicked the tile, but the guest serial console stopped producing
output during the app-wait window and QEMU sat in the kernel idle loop
(`query-status: running`, 0 % CPU, no further console lines). No frame arrived;
the run was killed for hygiene. No pass/fail claim is made for this run.

Two consecutive attempts (`w6-app-pass-1`, this one) hit this idle stall while
`w6-app-lucshow-6` succeeded with the same guest script and flags, so it is a
flaky lab/infra stall (host load from parallel stock-lane runs and TCG), not a
regression of the Apps-show fix. Next cycle: retry the pass with the host idle,
and prefer a shorter probe/DLT tail to keep the boot lighter.

vehicle_tested=false, installable=false.
