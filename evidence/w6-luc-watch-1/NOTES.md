# w6-luc-watch-1 — passive D-Bus watcher + explicit NSC registration window

Gated apps witness boot (`NAC_RT_LUC_PROBE=1 NAC_RT_SYSTEMD_SHIM=1
NAC_RT_DLT=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 NAC_RT_DBUS_WATCH=1`).
Apps tile FAIL (both attempt and retry): 0 px, shm INTERNET_ slots=0.

## What this boot added / observed

- New passive watcher `libNacDbusWatch.so` (match rules + libdbus filter; logs
  only, never calls/replies). It ran and captured NSM state signals
  (`NAC_DBUS_SIGNAL ... Consumer member=NodeState arg0=i2..i5`), proving the
  target-synthesis -> NSM node-state path again.
- No `ClientBroker.sgnShowMainScreen` signal appeared at all — the master
  never asked any app to show its main screen, even though the router called
  `sltLUCEnable` and the app had registered (`sltAlive` seen in the app log).
  This matches the decompiled master logic: `ClientBroker::sltLUCEnable()`
  only calls `startLUCApp()` (which is what emits `sgnShowMainScreen`) when
  its LUC-delayed flag is still set; the first call consumes it, and
  `HMIMaster::notifyAlive()` only starts the LUC app when
  `mRequestedAppId.indexOf(<app unit>) != -1` — and on this cold rootfs
  `readLastUserContext` failed (PCL not initialised), so the factory fallback
  never matches the Internet app's unit.
- Session hook now opens `BeginLUCRegistration` before the drive and calls
  `FinishLUCRegistration` after; NSC still logged no master-initiated
  `Updated LUC to:` (the master's RegisterWithLUC path needs the matching
  Last User Context, above).

## Next (built, not yet booted)

`nac-fake-unit.sh` + `NAC_RT_FAKE_UNITS=1`: run NSM/NSC/master inside a real
`name=systemd` cgroup `/system/<stock unit>.service` so libsystemd-login's
`sd_pid_get_unit()` resolves (exactly what real systemd provides). This is the
documented reason PCL/persistence failed ("NSM: Failed to retrieve systemd unit
name ... Sd return: -2"). With the master's unit name
`ovip-sys-hmi-uifwkmasterprocess.service`, the persistence client maps its data
to `/Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/...`, where
`NAC_RT_SEED_HMI_LUC=1` seeds the stock Last User Context file
(`luc@ovip-sys-conn-internet-app.service`) that a real previous boot writes.
If `readLastUserContext` then loads it, `notifyAlive(unit)` matches the
substring and the master's own "LUC delay start" timer calls `startLUCApp()`
-> `sgnShowMainScreen` (the watcher will see it).

vehicle_tested=false, installable=false, installability_verified=false.
