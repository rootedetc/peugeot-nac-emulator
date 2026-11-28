# w6-sbx5 — six-tile witness, SMP=1 with raised first-swap budget — NO-CLAIM

**Date:** 2026-11-28 · Same host/QEMU as w6-sbx4.
**Lane:** `NAC_RT_SMP=1 NAC_RT_COMBINED_HMI_WAIT=3600
NAC_RT_NAV_WAIT_SECS=600 SIX_EVIDENCE=evidence/w6-sbx5`.

## Verdict — FAIL (witness carousel deadline), no-claim

- `SIX TIMEOUT before carousel` at the witness's own `SIX_DEADLINE`
  (default 1800 s): the HMI still had not produced its first EGL swap
  within ~30 min at 1 vCPU. Zero `rcu_preempt` warnings again.
- Retry (w6-sbx6) raises BOTH budgets:
  `NAC_RT_COMBINED_HMI_WAIT=5400 SIX_DEADLINE=14400`.
