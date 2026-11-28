# w6-sbx8 (attempt 1) — six-tile witness, QEMU 10.0.13 + NAC_RT_SMP=1 — NO-CLAIM (aborted)

**Date:** 2026-11-28 · **Host:** Debian 13 sandbox, 5 vCPU / 5 GiB, no KVM ·
**Lane:** `NAC_RT_SMP=1 NAC_RT_COMBINED_HMI_WAIT=5400 NAC_RT_COMBINED_CAROUSEL_WAIT=3600
SIX_DEADLINE=18000 NAC_TILE_WAIT_SECS=1800 NAC_TILE_FAIL_FAST_SECS=900
NAC_RT_NAV_WAIT_SECS=600 SIX_EVIDENCE=evidence/w6-sbx8`, QEMU **10.0.13**
(trixie debs in `~/.local/qemu`), via `tools/qemu_gate.sh`, snapshot=on.

## What happened

- Started 10:50 UTC. `NAC_HMI_START_BEGIN`/`NAC_HMI_START_END` seen, then
  **`NAC_RT_DISPCFG_FAIL` + `NAC_RT_DISPMGR_TIMEOUT`** fired (~45 min in) and
  `NAC_RT_COMBINED_HMI_READY` never appeared. `rcu_preempt` warnings: **0**.
- This is the exact "base (smp1, multi, 1G)" wedge already recorded in
  `notes/BOOT-SPEED-2026-11-25.md` row 56 for **QEMU 10 + SMP=1**
  (DISPMGR_TIMEOUT≈50 min, master never owns `org.ovip.uifwk`). The clean
  SMP=1 runs on this host class (w6-sbx4/6/7, first swap 798–838 s, zero RCU
  warnings) all used **QEMU 7.2.22** (bookworm debs). QEMU 10 + SMP=4 is clean
  (sbx3-q10: carousel 102.3 s, all 7 markers, no DISPMGR markers).
- Verdict: **no-claim, run aborted** at 11:35 UTC before any tile. Nothing
  here is a tile pass/fail. Conclusion recorded: on this host class the
  tile-capable slow lane is SMP=1 **with QEMU 7.2**, not QEMU 10.

## Retry

Same lane with `NAC_QEMU=~/.local/qemu72/usr/bin/qemu-system-arm` (bookworm
QEMU 7.2.22) — w6-sbx8 attempt 2. Do not re-run SMP=1 under QEMU 10.
