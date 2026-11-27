# nav-pcl-fix-1 — B3/T-NAV-1 root cause FOUND and FIXED: GenKit pclInitLibrary -32 = GDBus default bus path missing in chroot

**Date:** 2026-11-27 ~10:30–11:00 UTC · **Host:** 5-vCPU Debian-13 sandbox, QEMU 7.2.22 (/tmp/q), `NAC_RT_SMP=4`, snapshot=on, `NAC_RT_QUIET_KERNEL=1`, interactive combined lane driven via extra.cmd.
**vehicle_tested=false, installable=false.**

## Root cause chain (all observed, not inferred)

Before (spy-lines-before.txt, probe without DBUS_SYSTEM_BUS_ADDRESS in the
`env -i` launch):
```
NAC_PCL_SPY g_dbus_address_get_for_bus_sync type=1 addr=unix:path=/var/run/dbus/system_bus_socket
NAC_PCL_SPY g_dbus_connection_new_for_address_sync addr=unix:path=/var/run/dbus/system_bus_socket flags=9 conn=(nil)
NAC_PCL_SPY persIpcRegisterToPAS app=genkit rc=-1376255 (0xffeb0001)
NAC_PCL_SPY pclInitLibrary app=genkit shutdown=0 rc=-36 (0xffffffdc)
```
After (spy-lines.txt, with `DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket`
added to the GenKit/NavKit `env -i` list):
```
NAC_PCL_SPY g_dbus_address_get_for_bus_sync type=1 addr=unix:path=/run/dbus/system_bus_socket
NAC_PCL_SPY g_dbus_connection_new_for_address_sync addr=unix:path=/run/dbus/system_bus_socket flags=9 conn=0x75506008
NAC_PCL_SPY persIpcRegisterToPAS app=genkit rc=0 (0x0)
NAC_PCL_SPY pclInitLibrary app=genkit shutdown=0 rc=0 (0x0)
CPersistence::CPersistence(): persistence library initialized
CPersistencePaths::CreatePath: Created path: /Data/mnt-wt/genkit/node/{Fuel,EMI,Parking}/dynamic_poi.sqlite with handle: 1..3
```

So: GDBus (libgio) resolves G_BUS_TYPE_SYSTEM to its compiled-in default
`/var/run/dbus/system_bus_socket`, which does **not** exist in the chroot
(the lane's dbus-daemon listens on `/run/dbus/system_bus_socket`, exported as
DBUS_SYSTEM_BUS_ADDRESS). libdbus-based tools (dbus-send) worked anyway
(Debian-patched default), which is why earlier bus checks passed while GDBus
failed. `persIpcRegisterToPAS` then failed (-0x14ffff), pclInitLibrary
returned -0x24 (-36), the PCL init counter stayed 0, and every later PCL call
(pclFileCreatePath / pclCheckDataAccess / pclLifecycleSet) returned -32 —
the "-32" decoded in `decomp/pcl-all.c`.

## Enabler fixes committed this session (all opt-in, in emulator-rt only)

1. `hmi-start.sh` persists `NAC_RT_FAKE_UNITS`/`NAC_RT_STAT_SPY`/`NAC_RT_STAT_SPY_ALL`/
   `NAC_RT_NAV_WAIT_SECS` into `/tmp/nac-tile-diag.env`; `nac-tile-apps.sh`
   sources it **and exports** the switches (child wrappers only see exported
   vars — sourcing alone left `NAC_FAKE_UNIT` silent, found via `sh -x`).
2. `nac-tile-apps.sh` nav-stack launches: fake-unit + STAT_SPY LD_PRELOAD as a
   ready env word (parse-time `"LD_PRELOAD=${LD_PRELOAD:-}"` expanded empty in
   the child), and `DBUS_SYSTEM_BUS_ADDRESS=$DBUS_SYSTEM_BUS_ADDRESS` through
   `env -i` (the actual fix).
3. `nac_dbus_watch.c` also matches `org.genivi.persistence.admin` (PAS) traffic.
4. New opt-in `libNacPclSpy.so` (`nac_pcl_spy.c`) interposes `pclInitLibrary`,
   `persIpcRegisterToPAS`, `g_bus_get_sync`, `g_dbus_proxy_new_sync`,
   `g_dbus_address_get_for_bus_sync`, `g_dbus_connection_new_for_address_sync`
   and logs the real return codes (GenKit's PCL DLT context never registers —
   no /tmp/dlt FIFO in the chroot — so PCL's own DLT error strings are
   suppressed; the interposer is the working oracle).
5. `NAC_RT_QUIET_KERNEL=1` (existing knob) stops RCU-stall dumps from flooding
   the serial console (they were dropping extra.cmd output).
6. `NAC_RT_NAV_WAIT_SECS` knob (default 20) for the MapMatchedPosition bus wait —
   GenKit's PCL init + provider registration takes minutes under TCG.

## Status after the fix

GenKit (pid 8207) initializes PCL (rc=0), creates its 3 POI paths, and keeps
running; per-key RCT errors changed from -32 to -37/-7 (missing ERG_OVIP_* rows
in the synthetic genkit RCT — data-level, non-fatal). It had NOT yet owned
`org.genivi.navigationcore.*` when the probe ended (log stuck at logCfg.xml
load under TCG), so NavigationApp still aborts with ServiceUnknown if launched
too early — hence the new wait knob. nav-rct-9 witness run with the fix +
600 s wait is the acceptance test (pending at commit time).

## Reproduce

```sh
export NAC_QEMU=/tmp/q/usr/bin/qemu-system-arm   # bookworm 7.2.22 in /tmp/q
export LD_LIBRARY_PATH=/tmp/q/usr/lib/x86_64-linux-gnu:/tmp/q/lib/x86_64-linux-gnu
NAC_RT_QUIET_KERNEL=1 NAC_RT_SYSTEMD_SHIM=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 \
NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_HMI_LUC=1 NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 \
NAC_RT_SEED_RCT_NAV=1 NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_RT_TILE_LUC_SET_APP=1 \
NAC_RT_DBUS_WATCH=1 NAC_RT_STAT_SPY=1 NAC_RT_DLT=1 NAC_RT_SMP=4 NAC_RT_APPS=0 \
sh tools/qemu_gate.sh python3 -u tools/run_visible_emu.py --mode combined --skip-build \
  --console-commands --headless --ports 5555 --stream-names 5555=hmi --scale 1
# then in the run dir: sh /tmp/nac/nac-tile-apps.sh start nav  (via extra.cmd)
# and read /tmp/nac-tile-apps/genkit.log for NAC_PCL_SPY lines
```
