# M5 boot 3 — FULL-OS WITNESS **PASS** (default no-display lane)

Evidence files: `console.log`, `console.txt`, `markers.json`, `units.tsv`,
`failed-units.txt` (empty), `names.tsv`, `procs.tsv`, `summary.md`,
`qemu-argv.txt`.

Image: `emulator-rt/images/rt-stock-full.cpio.gz` display=0.
Command: `python3 tools/stock_full_boot.py --timeout 1200` (self-gated).
Host result: **FULL-OS WITNESS PASS**, `stopped=report-done`, 17 s wall,
0 failed units, 17 watched units.

## Milestone markers

```
NAC_FULLOS_INITRD_ENTRY init=stock-overlay/init pid=1
NAC_FULLOS_INITRD_ROOT root=mmcblk3 init=/sbin/init
NAC_FULLOS_INITRD_ROOTFS mounted=1
NAC_FULLOS_STAGE_ETC copy=1 entries=454
NAC_FULLOS_STAGE_ETC overlay=1
NAC_FULLOS_STAGE_MASKS applied=1
NAC_FULLOS_STAGE_ETC bind=1 path=/mnt/root/etc/systemd/system
NAC_FULLOS_STAGE_SCRIPTS installed=1
NAC_FULLOS_STAGE_DONE
NAC_FULLOS_BUS_READY addr=unix:path=/run/dbus/system_bus_socket waited=0s
[  OK  ] Reached target Multi-User System.
[  OK  ] Reached target NAC full-OS QEMU target (stock systemd + stock units).
NAC_FULLOS_SYSTEM state=unknown waited=60s
NAC_FULLOS_MULTIUSER active=active
NAC_FULLOS_FAILED_COUNT n=0
NAC_FULLOS_READY verdict=ok failed_units=0
NAC_FULLOS_REPORT_DONE
```

`is-system-running` answers `unknown` on this systemd build even though
multi-user is active and all `systemctl` unit queries work; the host and report
accept that (the unit state is authoritative).

## D-Bus owners (real stock system bus)

| name | owner |
|---|---|
| `org.freedesktop.DBus` | 1 |
| `org.freedesktop.systemd1` | 1 |
| `org.ovip.uifwk` | 1 |
| `org.ovip.uifwk.hmilc` | 1 |
| `com.ovip.uifwk.internalApplicationService` | 1 |
| `org.genivi.NodeStateManager` | 1 |
| `com.contiautomotive.InfrastructureServices.DateAndTime` | 1 |
| `com.contiautomotive.carinfo` | 1 |
| `com.ovip.afw.ApplicationExecutionControl` | 1 |
| `com.contiautomotive.DisplayManager` | 0 (display unit skipped by design) |

## Live processes

NodeStateManager, node-startup-controller, ApplicationFwkCore,
UIFwkMasterProcess, **HMIInternalApplication**, HMISystemApplication, CarInfo,
date-and-time, DisplayConfigurationService, dbus-daemon.
`DispMgrDaemon` is absent because its unit is condition-skipped without
`/tmp/.X11-unix/X0`.

## Unit table (17 watched, 0 failed)

`multi-user.target` active; `nac-prepare` active/exited; `dbus` active/running;
NSM, NSC, HMI LUC, ApplicationFwkCore, DisplayConfigurationService, UIFwk
master, HMI app, HMISystemApplication, CarInfo, date-and-time and dlt all
active/running. `nac-xvfb`, `ovip-core-ssw-display-manager` and
`ovip-sys-hmi-uifwksurfacemanager` are inactive/dead: the first has no guest script
in this image, the other two are condition-skipped without Xvfb :0.

This is the Level-B milestone: the **stock systemd owns the boot**, the real
stock bus is in use, and NSM/master/HMI are started by stock units, not by
`rt-start.sh`. The `--with-display` pixel lane and the W2-W4 mocks are the next
steps.
