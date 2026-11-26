# M5 boot 2 — stock systemd owns the boot (milestone markers reached)

Evidence: `console.log`, `console.txt`, `markers.json`, `units.tsv`,
`failed-units.txt`, `names.tsv`, `procs.tsv`, `summary.md`, `qemu-argv.txt`.

Image: `rt-stock-full.cpio.gz` display=0 (before the display-manager/Surface
Manager conditions and before the BUS_READY/state false-negative fixes; those
fixes are in the tree but this boot ran the prior image).

## Markers reached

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
[  OK  ] Reached target Multi-User System.
[  OK  ] Reached target NAC full-OS QEMU target (stock systemd + stock units).
NAC_FULLOS_MULTIUSER active=active
NAC_FULLOS_REPORT_DONE
```

The real stock system bus is the one in use: seven names owned, including
`org.freedesktop.DBus`, `org.freedesktop.systemd1`, `org.ovip.uifwk`,
`org.ovip.uifwk.hmilc`, `org.genivi.NodeStateManager`,
`com.contiautomotive.InfrastructureServices.DateAndTime`,
`com.contiautomotive.carinfo`, `com.ovip.afw.ApplicationExecutionControl`.
Live processes sampled: NodeStateManager, node-startup-controller,
ApplicationFwkCore, UIFwkMasterProcess, **HMIInternalApplication**,
HMISystemApplication, CarInfo, date-and-time, DisplayConfigurationService,
dbus-daemon.

## Failed-unit table (2)

| unit | state | reason |
|---|---|---|
| `ovip-core-ssw-display-manager.service` | failed | `DispMgrDaemon` waited for a display and aborted with signal 6 after ~10 min guest time (`operation timed out. Aborting with crashDump`) |
| `ovip-sys-hmi-uifwksurfacemanager.service` | failed | `SurfaceManager` SIGSEGV (signal 11) after 10 min, no display/compositor |

Both are display-stack units. The current tree adds
`ConditionPathExists=/tmp/.X11-unix/X0` (and `After=nac-xvfb.service`) so the
default no-display lane **skips** them; `--with-display` runs them against
Xvfb :0.

`ovip-sys-hmi-uifwkappprocess.service` is `activating/start`: the stock HMI
binary is alive (PID sampled) but its Type=notify READY never arrives under
`-platform offscreen`. `com.ovip.uifwk.internalApplicationService` and
`com.contiautomotive.DisplayManager` are owner=0 for the same display reason.

## Two host-side false negatives (fixed in the tree, not in this image)

1. `NAC_FULLOS_BUS_FAIL`: `dbus-send GetId` was checked as `grep '^string'`, but
   dbus-send 1.8 indents the value. The bus was up (all seven names owned). The
   fix retries GetId for 30 s, matches `string`, and prints
   `NAC_FULLOS_BUS_READY`.
2. `NAC_FULLOS_SYSTEM state=unknown`: this image's `systemctl is-system-running`
   answers `unknown` while multi-user is active and all unit queries work. The
   report now accepts running/degraded/starting/unknown and the host verdict
   requires multi-user + the name table instead of the state string.

This boot therefore proves the milestone markers (systemd multi-user + real
system bus + NSM + master + live HMI process) but the host verdict was
**PARTIAL** because of those two probe bugs. A later image with the fixes is a
host PASS candidate; do not quote this directory as a PASS.
