# w6-luc-persist-1 — fake systemd units fix PCL identity; factory persistence data is the remaining blocker

Gated apps witness boot: `NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1
NAC_RT_DLT=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 NAC_RT_DBUS_WATCH=1
NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_HMI_LUC=1 NAC_RT_APP_SERVICES=1
NAC_TILE_MASTER_LUC=0 SIX_TILES=apps SIX_TILE_RETRIES=1`. Apps tile still
FAIL (attempt + retry, 0 px, `shm.screens.uifwk.ovip` INTERNET_ slots=0).

## What this boot proved (new)

1. **Fake systemd unit cgroups work.** `nac-fake-unit.sh` mounted a real
   `name=systemd` cgroup hierarchy and put the processes in
   `/system/<stock unit>`:
   ```
   NAC_FAKE_UNIT ok unit=node-startup-controller.service pid=624
   NAC_FAKE_UNIT ok unit=ovip-sys-hmi-uifwkmasterprocess.service pid=651
   ```
   Consequently `sd_pid_get_unit()` resolves (exactly what real systemd
   provides): the **NSM `Failed to retrieve systemd unit name ... Sd return:
   -2` error is gone** (0 occurrences; it appeared in every earlier boot),
   and the persistence client library now identifies the master as
   `ovip-sys-hmi-uifwkmasterprocess`:
   ```
   UIMP PCL- [pclCheckDataAccess: Not RCT available for application ovip-sys-hmi-uifwkmasterprocess]
   ```
   i.e. PCL progresses past the systemd-unit lookup to the RCT lookup.
2. **The persistence RCT/factory data is not in the shipped emulator
   artifacts.** PCL needs the app's Persistence RCT (`resource-table-cfg.itz`,
   `configurable-default-data.itz`, ...) and the factory data partition
   (`/Data/...`): a live `find / -name '*.itz'` in the mounted rootfs found
   **nothing**, and `/Data` in the diagnostic lane is only the emulator tmpfs
   (`mnt-wt`, `mnt-rd`, `public`, `shared`). The `.itz` names only appear as
   strings inside binaries in `rootfs-sd.img`; no data file is shipped.
   Therefore `HMIMaster::readLastUserContext()` cannot load the Last User
   Context (`hmi-ovip-luc-application.txt`) and falls back to an **empty**
   persisted app id (the two static fallback QStrings are .bss/empty), so
   `HMIMaster::notifyAlive(unit)` can never match and
   `startLUCApp()`/`sgnShowMainScreen` never run (the D-Bus watcher saw no
   ClientBroker `sgnShowMainScreen` in any boot).
3. NSM again reached FullyOperational(5) after the fake-unit boot (sample 2:
   `GetNodeState -> (5,1)`), StartUnit `luc@...` worked, and the LUC session
   registrations are accepted (see `w6-luc-session-2`). The Apps/Nav show half
   is now **blocked by missing factory persistence data**, not by the
   emulated systemd/NSM/NSC logic.

## Why this is not fixable with another reply-shim

The filter is inside the shipped master process: `notifyAlive()` requires
`mRequestedAppId.indexOf(<unit>) != -1`, and `mRequestedAppId` is populated
only through PCL. Synthesising `sgnShowMainScreen` from a helper does not
work either: the app's QtDBus proxy filters the signal sender
(`org.ovip.uifwk`), which only the real master owns (the router already emits
that signal from its own unique name; the app ignores it).

## Honest next options (recorded, none silently faked)

- A. Reconstruct/obtain the missing factory persistence RCT data
  (`resource-table-cfg.itz` + `configurable-default-data.itz` + per-app RCTs)
  from a real NAND persistency partition dump; then PCL works and the stock
  LUC show path can run unchanged.
- B. Treat the master's persisted LUC as an emulator data fixture by writing
  the QString the persistence fallback would load *into the master process*
  (runtime state injection via a preload fixture) — documented workaround,
  not a stock-flow proof; would need explicit owner sign-off.
- C. Keep Apps/Nav recorded BLOCKED and keep the four working tiles + stock
  lane honest.

vehicle_tested=false, installable=false, installability_verified=false.
