# nav-rct-9 — witness run after the PCL bus-path fix: pclInitLibrary rc=0, CreatePath ok; app still aborts (name not owned in time), NavKit NDS crash remains

**Date:** 2026-11-27 ~10:58–11:10 UTC · **Host:** 5-vCPU Debian-13 sandbox, QEMU 7.2.22 (/tmp/q), `NAC_RT_SMP=4 NAC_RT_QUIET_KERNEL=1 NAC_RT_NAV_WAIT_SECS=600`, snapshot=on.
**vehicle_tested=false, installable=false.**

## Command (exact)

```sh
NAC_RT_QUIET_KERNEL=1 NAC_RT_SYSTEMD_SHIM=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 \
NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_HMI_LUC=1 NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 \
NAC_RT_SEED_RCT_NAV=1 NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_RT_TILE_LUC_SET_APP=1 \
NAC_RT_DBUS_WATCH=1 NAC_RT_DBUS_WATCH_SECS=3600 NAC_RT_STAT_SPY=1 NAC_RT_DLT=1 \
NAC_RT_DBUS_TRACE=0 NAC_RT_SMP=4 NAC_RT_NAV_WAIT_SECS=600 \
SIX_TILES=nav SIX_EVIDENCE=evidence/nav-rct-9 SIX_APP_WAIT=600 SIX_DEADLINE=3200 \
SIX_TILE_RETRIES=0 SIX_DIAG=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

## Observed (console-final.log)

```
NAC_PCL_SPY g_dbus_connection_new_for_address_sync addr=unix:path=/run/dbus/system_bus_socket flags=9 conn=0x75606008
NAC_PCL_SPY persIpcRegisterToPAS app=genkit rc=0 (0x0)
NAC_PCL_SPY pclInitLibrary app=genkit shutdown=0 rc=0 (0x0)
CPersistence::CPersistence(): persistence library initialized
CreatePath: Created path: /Data/mnt-wt/genkit/node/{Fuel,EMI,Parking}/dynamic_poi.sqlite (handle 1..3)
NAC_TILE_NAV_STACK launch=NavKitApp / launch=GenKit
NAC_TILE_APP_BUSY tile=nav
NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation
SIX nav home=True open=False launched=false pass=False
```

- The -32 blocker is gone in the witness lane too (pclInitLibrary rc=0, paths
  created). See `evidence/nav-pcl-fix-1/` for the before/after spy lines.
- Still failing: GenKit had not owned `org.genivi.navigationcore.MapMatchedPosition`
  before the witness's launch re-issue started NavigationApp (which then aborts
  rc=134 ServiceUnknown), and NavKitApp still crashes in `libNavKit.NDS.so`
  (backtrace in console-final.log). No `ready=`/`timeout=MapMatchedPosition`
  line printed — concurrent `start nav` re-issues race the 600 s wait_owner.
- Honest status: nav open=false. Next: single `start nav` with the 600 s wait
  and no witness re-issue (or re-issue only after `NAC_TILE_APP_LAUNCH`), watch
  for the name; then the NDS crash REA. Remaining -37/-7 per-key errors are
  missing ERG_OVIP_* rows in the synthetic genkit RCT (data-level).
