# w6-sbx7 — six-tile witness, SMP=1 with the carousel knob — NO-CLAIM (analysis run)

**Date:** 2026-11-28 · Same host/QEMU 7.2.22.
**Lane:** `NAC_RT_SMP=1 NAC_RT_COMBINED_HMI_WAIT=5400
NAC_RT_COMBINED_CAROUSEL_WAIT=3600 SIX_DEADLINE=18000`.

## Verified observations

- Carousel reached: `NAC_RT_COMBINED_HMI_READY=1 first_swap_wait=798s`
  → `NAC_RT_COMBINED_CAROUSEL_READY` — the whole HMI boot is clean at
  SMP=1 (zero `rcu_preempt` warnings).
- media tile: the witness reported `app died before bus ownership` twice,
  BUT the guest then printed `NAC_TILE_APP_ALREADY tile=media pid=19701` —
  **the app was alive**. The `NAC_TILE_APP_DIED` marker was a FALSE
  negative: `wait_owner`'s fast-fail assumes the app binary is visible in
  ps within 3 s; at 1 vCPU the app's exec takes minutes, so
  `app_pid <bin>` is empty at i=3 and the router declares DIED.
- Fix committed (`c7d5578`): the fast-fail budget is now
  `NAC_TILE_FAIL_FAST_SECS` (default 3 s unchanged); slow lanes set it
  high. Retry with raised budgets = `evidence/w6-sbx8`
  (`NAC_TILE_WAIT_SECS=1800 NAC_TILE_FAIL_FAST_SECS=900`).

## Consequence for the earlier SMP=4 failures

The w6-sbx1/w6-sbx3 `rc=134 Aborted` app exits at SMP=4 were real aborts
(right after `NAC_QT_NATIVE_INTERFACE_FALLBACK`), but the media result here
shows the lane can also report `DIED` for an app that is merely slow —
both facts must be kept separate when reading six-tile evidence.
