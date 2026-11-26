# W5 status-line reparent/grab experiment — HMI crash

Boot: 2026-11-26 22:27, `--with-display`, port 5564.

Experiment: after the real GroupLoader temperature item was found visible
(`item_vis=1`, 150x85), the bridge called `QQuickItem::setParentItem` on the
group item and `hmi_grab_statusbars()` immediately after the WHD sidebar
attach, hoping to pull the group QML into the sidebar window.

Result: **HMI SIGSEGV**, unit `ovip-sys-hmi-uifwkappprocess.service` failed.

```
Exception: Crash in HMIInternalAppl<2058>, thread 2679, signal 11,
  pc 76e9301c, lr 34f9fdb0
ovip-sys-hmi-uifwkappprocess.service: main process exited, code=dumped, status=11/SEGV
```

Before the crash the same boot showed:

```
NAC_RT_GROUP loader=0x2a08000 tag=row visibility=1 group=0x2a3cde0
  item=0x2a43710 item_vis=1 opacity=1.00 size=150x85
NAC_RT_GROUP loader=0x2a13c58 tag=row visibility=1 group=(nil) item=(nil)
```

The experiment was reverted. The stable control is
`evidence/m5-20261126-221017/` (PASS, 0 failed, sidebars + carousel; status-line
text remains absent for the window/parent reason documented there).
