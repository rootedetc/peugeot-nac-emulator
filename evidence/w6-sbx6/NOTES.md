# w6-sbx6 — six-tile witness, SMP=1, raised budgets — NO-CLAIM (superseded by w6-sbx7)

**Date:** 2026-11-28 · Same host/QEMU 7.2.22.
**Lane:** `NAC_RT_SMP=1 NAC_RT_COMBINED_HMI_WAIT=5400 SIX_DEADLINE=14400
SIX_EVIDENCE=evidence/w6-sbx6`.

## What happened

- The real HMI **did produce its first EGL swap at SMP=1**:
  `NAC_RT_COMBINED_HMI_READY=1 first_swap_wait=838s` — proof the HMI renders
  on this host when the MTTCG stalls are removed (zero `rcu_preempt`
  warnings for the entire run).
- The stock carousel then activated (`NAC_HMI_TRACE activate stock carousel`,
  first real render `nonblack=13983`), but the lane's carousel watcher had a
  hard-coded 600 s budget that had already expired before the 838 s first
  swap → `NAC_RT_COMBINED_CAROUSEL_TIMEOUT`. The run was stopped.
- Fix committed from this observation: the carousel wait is now
  `NAC_RT_COMBINED_CAROUSEL_WAIT` (default unchanged at 600 s;
  `5cdc772`), and the retry `evidence/w6-sbx7` raises it to 3600 s.
- extra.cmd probes fetched the in-guest HMI log while it booted (sidebar
  registers, QML screen registers, requestShow WELCOME → first render).
