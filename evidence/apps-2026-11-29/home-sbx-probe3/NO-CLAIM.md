# home-sbx-probe3 — NO-CLAIM (sandbox SMP=2, SIX_PREFLIGHT_WAIT=900: master never owned in 900 s)

`vehicle_tested=false`, `installable=false`. One gate slot (slot 1), QEMU
10.0.13 private prefix, `snapshot=on`. Same command as `home-sbx-probe2` but
`SIX_PREFLIGHT_WAIT=900 SIX_BOOT_RETRIES=2`, `NAC_RT_SMP=2`,
`SIX_EVIDENCE=evidence/apps-2026-11-29/home-sbx-probe3`.

## What happened

- Attempt 1: guard `NAC_MASTER_START_FAILED attempts=2`, then
  `NAC_RT_COMBINED_CAROUSEL_READY` (HMI up) — but the 900 s preflight ran
  77 probes with **no OWNED**: `SIX PREFLIGHT DEADLINE after 900s (probes=77,
  no OWNED); no click, no-claim`. No tile launch, no HOME, B1 probes and
  `runup_cleared` never fired. Witness boot-retried (`SIX_BOOT_RETRY
  reason=no_master attempt=2`); the operator stopped the run during attempt 2
  (same B8 class; see also `evidence/master-stall-2026-11-29/probe-sbx-a1`:
  the master never reaches its own `RequestName` on this host).

## No-claim

B1/B2 runtime verdicts remain unobserved **on this sandbox** — blocked by B8
(master never owns `org.ovip.uifwk` here; carousel renders but the broker
round cannot). These lanes need a host where the master owns the name in
<=900 s (the owner Mac: 28-35 s) — rerun the exact command in
`home-sbx-probe1/NO-CLAIM.md` there to decide B1/B2.

Evidence: `console-attempt1.log`, `console-no-master{,-end}.log`,
`summary.json`, `zz-final.png` (this dir).
