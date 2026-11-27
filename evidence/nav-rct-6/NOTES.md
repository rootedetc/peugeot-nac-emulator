# nav-rct-6 — instrumented nav run (STAT_SPY wrap + PAS watch matches): -32 persists; serial too lossy to capture spy/watch output

**Date:** 2026-11-27 ~08:56–09:10 UTC · **Host:** 5-vCPU Debian-13 sandbox (contended), QEMU 7.2.22 (/tmp/q), rebuilt initrd (watcher has `org.genivi.persistence.admin` matches; GenKit/NavKit launches wrapped with `nac-spy-exec.sh` and `LD_PRELOAD` kept through `env -i`), `NAC_RT_SMP=4`, snapshot=on, `NAC_RT_DLT=1 NAC_RT_DBUS_WATCH=1 NAC_RT_STAT_SPY=1 NAC_RT_STAT_SPY_ALL=1 NAC_RT_SEED_RCT_NAV=1 NAC_RT_FAKE_UNITS=1`.
**vehicle_tested=false, installable=false.**

## What changed vs nav-rct-5 (all committed, opt-in)

- `emulator-rt/guest-src/nac_dbus_watch.c`: watcher also matches
  `org.genivi.persistence.admin` signals + method calls (PAS registration).
- `emulator-rt/guest/nac-tile-apps.sh`: GenKit/NavKit fake-unit launches now go
  through `nac-spy-exec.sh` and keep `LD_PRELOAD` across `env -i`
  (`"LD_PRELOAD=${LD_PRELOAD:-}"`).
- `tools/six_tile_witness.py`: nav-death dump now also prints
  `head -60 genkit.log` and `grep NAC_DBUS_ /tmp/nac-dbus-watch.log`.

## Observed (console-final.log)

- Nav stack launches (twice — witness re-issue), still
  `NAC_TILE_NAV_STACK timeout=MapMatchedPosition`; NavigationApp SIGABRT rc=134
  (`org.genivi.navigationcore.MapMatchedPosition` ServiceUnknown).
- genkit.log: `CPersistence::CPersistence(): unable to initialize persistence
  library` + `CPersistencePaths::CreatePath ... error: -32` x3, then a long
  list of `CPersistenceSetting ... Error -32` for ERG_OVIP_* keys — all
  downstream of PCL not initialising.
- DLT capture (`NAC_RT_DLT_OK tcp_alive=1 bytes=118784`), GenKit pid 7634:
  `~DLT~ 7634~WARNING ~No application registered while trying to register
  ContextID PCL!` and `... PCOM!` — GenKit's DLT app registration never
  landed, so PCL's own DLT error strings ("Failed to register to PAS with
  error code N") are suppressed. (DLT logging failure is not the PCL failure.)
- `SIX_DIAG` ListNames: `org.genivi.persistence.admin` IS on the bus (PAS up).
- **The STAT_SPY / NAC_FAKE_UNIT / NAC_DBUS_ outputs were lost**: the serial
  console is flooded by RCU-stall task dumps (guest clock runs ~20x wall under
  TCG here; `ignore_loglevel` prints every stall) and `extra.cmd` deliveries
  are dropped — the echoed command lines appear in console-final.log but not
  their output. nav-rct-7 re-runs with `NAC_RT_QUIET_KERNEL=1` (drops
  `ignore_loglevel`; userspace NAC_* markers are direct /dev/console writes
  and are unaffected) to make the channel usable.

## Conclusion (honest)

Root cause still pinned to: **pclInitLibrary fails for GenKit → PCL init
counter stays 0 → every PCL call returns -32** (`decomp/pcl-all.c`:
`pclLifecycleSet` -0x20). pclInitLibrary's only hard failure paths are
`pclLockOpMutex`, `pers_admin_service_init_ipc` (-0x24 → "Failed to establish
IPC protocol for PCL" → "Failed to register to PAS with error code N" via
`persIpcRegisterToPAS` → `org.genivi.persistence.admin` D-Bus
`RegisterPersAdminNotification`). Which one fires for GenKit is exactly what
nav-rct-7's STAT_SPY paths + PAS method-call capture are for. nav open=false.
