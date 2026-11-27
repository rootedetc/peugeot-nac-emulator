# nav-rct-7 — quiet-kernel nav run: console clean, but tile launcher env gap confirmed

**Date:** 2026-11-27 ~09:15 UTC · **Host:** 5-vCPU Debian-13 sandbox, QEMU 7.2.22
(/tmp/q), initrd rebuilt, `NAC_RT_SMP=4`, snapshot=on,
`NAC_RT_QUIET_KERNEL=1 NAC_RT_DLT=1 NAC_RT_DBUS_WATCH=1 NAC_RT_STAT_SPY=1
NAC_RT_STAT_SPY_ALL=1 NAC_RT_SEED_RCT_NAV=1 NAC_RT_FAKE_UNITS=1`.
**vehicle_tested=false, installable=false.**

## Observed (console-final.log — now clean, 0 RCU-stall lines)

- `NAC_RT_QUIET_KERNEL=1` works as designed: no `rcu_preempt` task dumps, DLT
  lines readable, genkit/navkit log dumps land in console-final.log.
- Same failure: `timeout=MapMatchedPosition`, NavigationApp SIGABRT rc=134,
  genkit.log `unable to initialize persistence library` + CreatePath -32 x3.
- **Root cause of the missing instrumentation found:** `nac-tile-apps.sh` runs
  from the initramfs console shell, which does NOT inherit `NAC_RT_*` exports
  (only `enter-guest.sh` gets them via the typed entry line). The launcher
  only picks up switches persisted in `/tmp/nac-tile-diag.env`, which until
  now carried only the three trace switches. So `NAC_RT_FAKE_UNITS` /
  `NAC_RT_STAT_SPY` were "0" inside the nav-stack launch: no fake cgroup, no
  spy — hence no `NAC_FAKE_UNIT` line and no `NAC_STAT_SPY` lines in
  genkit.log in nav-rct-5/6/7. (This also explains the handover's open question
  "NAC_FAKE_UNIT ok never yet observed in genkit.log".)
- Fix committed: `hmi-start.sh` now also persists `NAC_RT_FAKE_UNITS`,
  `NAC_RT_STAT_SPY`, `NAC_RT_STAT_SPY_ALL` into `/tmp/nac-tile-diag.env`
  (consumed by nac-tile-apps.sh line 45). nav-rct-8 re-runs with them armed.

## Honest status

PCL init failure for GenKit still not attributed to a specific failing call;
nav-rct-8's STAT_SPY paths + PAS `org.genivi.persistence.admin` method-call
capture + `NAC_FAKE_UNIT ok` line are the next observables. nav open=false.
