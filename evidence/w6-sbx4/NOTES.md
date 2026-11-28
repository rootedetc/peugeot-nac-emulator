# w6-sbx4 — six-tile witness, QEMU 7.2.22 + NAC_RT_SMP=1 — NO-CLAIM

**Date:** 2026-11-28 · **Host:** Debian 13, 5 vCPU/~6 GiB, no KVM, QEMU 7.2.22
(Debian bookworm debs, ~/.local/qemu72).
**Lane:** as w6-sbx3 but `NAC_RT_SMP=1`.

## Verdict — FAIL (HMI first-swap deadline), but ZERO RCU warnings

- `NAC_RT_COMBINED_HMI_READY=0 first_swap_wait=240s`: the real HMI never
  produced its first `eglSwapBuffers` within the lane's default 240 s
  first-swap budget at 1 vCPU, so the witness stopped before the carousel.
- `rcu_preempt` warnings: **0** for the whole run (vs 30 on the 4-vCPU runs)
  — confirms the stall pattern is MTTCG/multi-vCPU related on this host.
- No tile was attempted (all `launched=false`); nothing here is a tile
  pass/fail.

## Takeaway

At `NAC_RT_SMP=1` this host needs `NAC_RT_COMBINED_HMI_WAIT` (guest-seconds
first-swap budget, default 240) raised far beyond default — the bench
shows the 4-vCPU HMI reaches first swap in ~30 s, and 1 vCPU is roughly
10× slower here. Retry recipe for the next agent:
`NAC_RT_SMP=1 NAC_RT_COMBINED_HMI_WAIT=3600 NAC_RT_NAV_WAIT_SECS=600
SIX_EVIDENCE=evidence/w6-sbx5 python3 tools/six_tile_witness.py`
(run through `tools/qemu_gate.sh`; expect several hours).
