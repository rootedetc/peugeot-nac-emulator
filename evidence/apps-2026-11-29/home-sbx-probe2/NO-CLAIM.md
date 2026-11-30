# home-sbx-probe2 — NO-CLAIM (sandbox SMP=2, both boot attempts no_master)

`vehicle_tested=false`, `installable=false`. One gate slot (slot 1, ports
5555-5561), QEMU 10.0.13 private prefix, `snapshot=on` diagnostic lane,
guest entry OK at 845 bytes. Host: Debian 13 sandbox, 5 vCPU / 6 GiB,
`NAC_RT_SMP=2` (middle point between the 4-vCPU RCU-stall pattern and slow
SMP=1; no `rcu_preempt` stall lines in either attempt).

Command: same as `home-sbx-probe1` but `NAC_RT_SMP=2` and
`SIX_EVIDENCE=evidence/apps-2026-11-29/home-sbx-probe2`.

## What happened (attempt 1, console-attempt1.log)

- `NAC_MASTER_WAIT owned=0` on both guard attempts, `NAC_MASTER_START_FAILED
  attempts=2` — but **later** `NAC_RT_COMBINED_CAROUSEL_READY` appeared
  (the master/HMI came up after the guard's 60 s x 2 window gave up).
- The witness preflight window (120 s) expired with no OWNED:
  `SIX PREFLIGHT DEADLINE after 120s (probes=10, no OWNED); no click, no-claim`.
- No tile launch, no HOME command, **B1 probes and `runup_cleared` never ran**.
- Witness then did its labelled boot retry (`SIX_BOOT_RETRY reason=no_master
  attempt=2`).

## Attempt 2 (console-attempt2.log, also `home-sbx-probe2-attempt2/`)

`boot_time_s=245.5 master_owned=False ... open=False home=False home_proof=none`
→ `SIX DONE pass=False`, no-claim.

## No-claim

B1 (`filter_ret`/probe A/B) and B2 (`runup_cleared`) remain unobserved on this
host: every boot so far stalls at the B8 master-own step within the witness
window. Next: `home-sbx-probe3` with `SIX_PREFLIGHT_WAIT=900
SIX_BOOT_RETRIES=2` so a late-owning master (seen in attempt 1) still gets the
tile click and the HOME command.

Evidence: `console-attempt1.log`, `console-attempt2.log`,
`console-no-master{,-end}.log`, `summary.json`, `zz-final.png` (this dir);
`home-sbx-probe2-attempt2/`.
