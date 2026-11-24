# M5 stable display — both stock WHD sidebars + carousel, 0 failed units

Boot: 2026-11-24 23:36, `--with-display`, image
`rt-stock-full.cpio.gz` display=1, command
`sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display --timeout 1800`.

Host verdict: **FULL-OS WITNESS PASS (software compositor)**,
`stopped=report-done+frame`, **0 failed units**.

## Frame (stock HMI carousel + both sidebars)

```
evidence/m5-20261124-233616/frame-1920x720-seq4-seq4.png
evidence/m5-20261124-233616/frame-1920x720-seq4-seq4.ppm
```

1920x720 RGB24, **466,755 non-black pixels** (33.8%); the left 320 px status
sidebar has 168,267 non-black pixels and the right has 167,624. The PNG shows
the real WHD carousel (Music/Phone/Navigation/Applications/Climate/Vehicle)
between the two Pixel_hd status sidebars. This is the bridge's documentated software compositor
(`NAC_RT_COMPOSE=1`) over real stock windows; no emulator-drawn UI.

## Markers

```
NAC_FULLOS_STAGE_COMPOSE=software marker=/run/nac-software-compose
NAC_FULLOS_SOFTWARE_COMPOSITOR=1 marker=/run/nac-software-compose
NAC_FULLOS_HMI_ASSETS_GROUPS=internal-only
NAC_FULLOS_HMI_ASSETS_WH_ART staged=12
NAC_FULLOS_HMI_ASSETS_AMBIANCE staged=18
NAC_RT_STATUSBAR_REGISTER side=LW name=STATUSBAR_LEFT ...
NAC_RT_STATUSBAR_REGISTER side=RW name=STATUSBAR_RIGHT ...
NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_25 ...
NAC_RT_STATUSBAR_ATTACH side=RW class=RWHDScreenUILogicZ5_QMLTYPE_26 ...
NAC_RT_STATUSBAR_SHOW_REQUEST side=LW ... call=1 side=RW ... call=1
NAC_RT_COMPOSE=1 note=software-compositor-real-windows
NAC_RT_STREAM_CONNECTED=10.0.2.2:5555
```

D-Bus owners present: `org.freedesktop.DBus`, `org.freedesktop.systemd1`,
`org.ovip.uifwk`, `org.ovip.uifwk.hmilc`, `org.genivi.NodeStateManager`,
`...DateAndTime`, `com.contiautomotive.carinfo`,
`com.ovip.afw.ApplicationExecutionControl`,
`com.contiautomotive.sensor`, `com.contiautomotive.sensorserver`.

## Unit state (17 watched, 0 failed)

`multi-user.target` active; prepare/Xvfb/net/HMI-assets active; dbus, NSM, NSC,
HMI LUC, ApplicationFwkCore, UIFwk master, HMISystemApplication, CarInfo,
date-and-time, dlt active/running.

`ovip-core-ssw-display-config.service`, `ovip-core-ssw-display-manager.service`
and `ovip-sys-hmi-uifwksurfacemanager.service` are **inactive/dead**: their
drop-ins require `!/run/nac-software-compose`; the software compositor path
skips the stock wayland zone/display units.

`ovip-sys-hmi-uifwkappprocess.service` is `activating/start`; the process, the
status bars and the carousel frame are live. `com.ovip.uifwk.internalApplicationService`
and the two display-manager names are owner=0 (warnings; see gaps).

## Exact SurfaceManager crash (diagnostic boot 23:27)

The diagnostic boot `evidence/m5-20261124-232743/` (no software-compose skip)
produced the exact in-process crash report:

```
NAC_RT_CRASH sig=11 pc=360f3be4 lr=37674f30 sp=7ece0028 fault=00000014
  pc_sym=wl_proxy_add_listener+0x0 in /usr/lib/libwayland-client.so.0
NAC_RT_CRASH_LR sym=_ZN5uifwk5zones14WaylandMonitorC1ERNS0_15WaylandIviShellERNS0_15WaylandListenerE+0x6c8
  in /usr/lib/ovip/UIFramework/ZoneManagement/libZoneManagement.so.1
```

Static ELF range scan agrees: pc is in
`libwayland-client.so.0.3.0` at base `0x360f0000` +0x3be4; lr is in
`libZoneManagement.so.1.0.0` at base `0x37610000` +0x64f30. Fault `0x14` is a
null dereference. `uifwk::zones::WaylandMonitor::WaylandMonitor` calls
`wl_proxy_add_listener` on a null proxy because the real winston/wayland
compositor does not exist under QEMU. The stock crashDump tarball was not
persisted to the report's `/tmp` (the preload crash reporter exits first);
`crash-extract.sh` correctly reports `state=absent`. The in-process crash line
plus the static range map are the crash report.

## DisplayConfigurationService / DispMgrDaemon

The diagnostic boot's DLT trace
(`/tmp/dltoffline/dlt_offlinetrace_*.dlt`) shows:

```
DCSV ... Display Configuration service successfully connected to D-Bus. V: 200
DCSV ... Display Configuration Service: D-Bus connection Id:  0
```

No `com.contiautomotive.DisplayConfigurationService` / `DisplayManager` name
ownership follows. `/proc/<pid>/syscall` shows
`hrtimer_nanosleep` with a 250 ms interval (`0xee6b280`) — the stock display
services' idle loop, not a blocking read. They cannot complete the wayland/zone
handshake without the Vivante compositor, so the software-compose path
condition-skips them; the bridge composes the real stock HMI windows instead.

## Remaining gaps

- Status-line **group text** (clock/temperature) is still empty in the
  sidebars; the Pixel_hd background/art and both status-bar windows are present.
  `internalApplicationService` owner=0 and the HMI unit `activating` are the
  likely readiness/group-visibility gates.
- `DisplayManager`/`DisplayConfigurationService` names are not claimed in this
  path by design; the stock wayland units are condition-skipped.
- HMI Type=notify READY not observed (`NotifyAccess=all` already set).
- The no-display PASS `evidence/m5-20261124-214519/` is unchanged; the
  software-compose marker only exists with `--with-display`.
