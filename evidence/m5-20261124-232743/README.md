# M5 display diagnostic — SurfaceManager crash map + sidebars attach

Boot: 2026-11-24 23:27, `--with-display`, stock wayland display units **not**
skipped (diagnostic boot; no `/run/nac-software-compose` in that image).
Image display=1; `SurfaceManager` preloaded with `/tmp/nac/libNacCrash.so` for
the exact in-process backtrace.

## Exact crash

```
NAC_RT_CRASH_HANDLER_ARMED
NAC_RT_CRASH sig=11 pc=360f3be4 lr=37674f30 sp=7ece0028 fault=00000014
  pc_sym=wl_proxy_add_listener+0x0 in /usr/lib/libwayland-client.so.0
NAC_RT_CRASH_LR sym=_ZN5uifwk5zones14WaylandMonitorC1ERNS0_15WaylandIviShellERNS0_15WaylandListenerE+0x6c8
  in /usr/lib/ovip/UIFramework/ZoneManagement/libZoneManagement.so.1
```

Static ELF range scan: `pc` is `libwayland-client.so.0.3.0` at base
`0x360f0000` +0x3be4; `lr` is `libZoneManagement.so.1.0.0` at base
`0x37610000` +0x64f30; fault `0x14` is a null-dereference offset.
`uifwk::zones::WaylandMonitor::WaylandMonitor` calls `wl_proxy_add_listener`
on a null wayland proxy. Root cause: no winston/wayland compositor under QEMU.

The stock `crash.SurfaceManager-11.*-full.tar` is not persisted to the report's
`/tmp`: `NAC_FULLOS_CRASH_REPORT state=absent` and `find` found nothing. The
preloaded crash reporter exits before the stock crashDump tarball is written;
the in-process line above is the crash report. `/tmp/crash_reports/tmp` exists
but is empty in the report namespace.

## DisplayConfigurationService / DispMgrDaemon

DLT offline trace (filtered) from this boot:

```
DCSV ... Display Configuration service successfully connected to D-Bus. V: 200
DCSV ... Display Configuration Service: D-Bus connection Id:  0
```

No `com.contiautomotive.DisplayConfigurationService` / `DisplayManager` name
ownership follows. `/proc/<pid>/syscall` for DispMgrDaemon:
`hrtimer_nanosleep` 250 ms (`0xee6b280`) — the stock display service idle loop.
The stock wayland display services cannot complete the zone handshake without
winston; they are condition-skipped in the stable software-compose path.

## Sidebars (pre-skip diagnostic)

```
NAC_RT_STATUSBAR_REGISTER side=LW name=STATUSBAR_LEFT ...
NAC_RT_STATUSBAR_REGISTER side=RW name=STATUSBAR_RIGHT ...
NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_25 ...
NAC_RT_STATUSBAR_ATTACH side=RW class=RWHDScreenUILogicZ5_QMLTYPE_26 ...
NAC_RT_STATUSBAR_SHOW_REQUEST side=LW ... call=1 side=RW ... call=1
NAC_RT_COMPOSE=1 note=software-compositor-real-windows
```

Frame: `frame-1920x720-seq6-seq6.png` (both sidebars + carousel). The stable
PASS directory is `../m5-20261124-233616/`.
