# nav-rct-5 — nav tile with rebuilt initrd (PAS watch matches + spy wraps): same -32, app aborts

**Date:** 2026-11-27 ~08:52 UTC · **Host:** 5-vCPU Debian-13 sandbox, QEMU 7.2.22
(/tmp/q), initrd rebuilt from guest sources, `NAC_RT_SMP=4`, snapshot=on,
`NAC_RT_DLT=1 NAC_RT_DBUS_WATCH=1 NAC_RT_STAT_SPY=1 NAC_RT_STAT_SPY_ALL=1
NAC_RT_SEED_RCT_NAV=1 NAC_RT_FAKE_UNITS=1`.
**vehicle_tested=false, installable=false.**

## Observed (console-final.log, summary.json)

- Nav stack launched (NavKitApp + GenKit), `timeout=MapMatchedPosition`;
  NavigationApp SIGABRT rc=134 (ServiceUnknown
  `org.genivi.navigationcore.MapMatchedPosition`); `SIX nav open=false
  home=false`, pass=False.
- genkit.log tail: `unable to initialize persistence library`, CreatePath
  -32 x3 — unchanged from nav-rct-4, so the RCT rows are still not the
  blocker; PCL init itself fails for GenKit.
- New observable: GenKit's DLT context registration warns `No application
  registered while trying to register ContextID PCL!` (DLT app reg did not
  land under `env -i`), which suppresses PCL's own DLT error strings.
- Spy/watcher output did not reach the console (serial flooded by RCU stall
  dumps; `env -i` had also dropped LD_PRELOAD before the nav-rct-6 fix).

See `evidence/nav-rct-6/NOTES.md` for the follow-up run and the decoded -32
chain (`decomp/pcl-all.c`: `pclLifecycleSet` returns -0x20 when the PCL init
counter is 0; pclInitLibrary's hard failure is `pers_admin_service_init_ipc`
→ PAS `RegisterPersAdminNotification` over `org.genivi.persistence.admin`).
