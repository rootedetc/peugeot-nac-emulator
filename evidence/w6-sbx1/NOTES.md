# w6-sbx1 — six-tile witness, first sandbox run (NAC_RT_SMP=4) — NO-CLAIM

**Date:** 2026-11-28 · **Host:** Debian 13, 5 vCPU/5 GiB, QEMU 10.0.13 (Debian
debs extracted to ~/.local/qemu), TCG thread=multi, snapshot=on.
**Lane:** `NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 NAC_RT_DBUS_TRACE=0
NAC_RT_NAV_WAIT_SECS=600 SIX_EVIDENCE=evidence/w6-sbx1
python3 tools/six_tile_witness.py` (diagnostic rt.cpio.gz, tile router).

## Verdict — FAIL, recorded as no-claim (host/MTTCG degradation, not a lane regression)

- phone: **open=true** (11904 px, real frame `04-phone-open.png`), HOME
  home=False (input queued=False during HOME click)
- media / nav / settings: app aborts (`rc=134`, `app died before bus ownership`)
- apps / drive: `NACI click rejected`, no stream connect, TIMEOUT stage=2
- `SIX DONE pass=False`

## Root-cause class (matches the earlier dbg-run pattern in B2/T-APPS-2 history)

After `NAC_TILE_APP_SHOW_SENT tile=media`, the guest kernel began
`rcu_preempt detected stalls on CPUs/tasks {0,1,2,3}` rotating across all
four vCPUs, with only swapper/idle in the task dumps — the same rotating
RCU-stall signature the previous agent recorded for failed 4-CPU runs
(working runs booted 1 CPU; the kernel cause of the MTTCG race remains
unproven). Under this stall pattern tile apps abort (rc=134) and input
faults (`queued=False`) accumulate.

Environment deltas vs the recorded PASS runs: QEMU 10.0.13 vs 7.2.22/11.1.3,
5-vCPU host. The same host boots the diagnostic lane to
`NAC_RT_COMBINED_CAROUSEL_READY` in **107.9 s** at SMP=4
(`evidence/boot-bench/sbx-q10.json`), so raw boot speed is NOT the issue;
the failures appear when 4 vCPUs + MTTCG race the shipped kernel on this
QEMU build. Next run (w6-sbx2) uses `NAC_RT_SMP=1`.
