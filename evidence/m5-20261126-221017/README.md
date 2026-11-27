# W5 status-line diagnosis — stock group objects live, pixels still not in the sidebar grab

Boot: 2026-11-26 22:10, `--with-display`, port 5562,
`sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display --timeout 1800 --stream-port 5562`.

Verdict: **FULL-OS WITNESS PASS**, **0 failed units**, both WHD sidebars and the
carousel stream. The status-line **text is still not present in the PNG**; this
directory is the stable PASS + exact status-line state, not a clock/temperature
claim.

Frame: `frame-1920x720-seq4-seq4.png` (1920x720; sidebars + carousel; the
top 86 px of both sidebars are black, no temperature/clock pixels).

## What is now proven on the real stock path

* The master `/com/ovip/afw/HmiAfwk/*` objects remain absent
  (`NAC_FULLOS_HMIAFKW_STATE internal=0 settings=0 com=0`), but QSF loads the
  real plugin in the HMI process:
  `NAC_HMI_QSF pid=... end iface=com.ovip.afw.HmiAfwk.InternalAppInterface object=0x... error=0`,
  same for `SettingsInterface`, `CommandManagerInterface`, `WidgetSettings`.
* The broker method with a struct ClientId is accepted. After an explicit
  `allocateBroker`/`sltStartSession(base=com.ovip.uifwk.internalApplicationService)`/
  `sltInitializationDone`/`setHMIInternalAppId`, the real master emits:
  ```
  NAC_SNIFF_SIGNAL member=sgnShowStatusLineGroup path=/Public/Broker sig=vis
    arg0=v( arg0=r( arg0=s:HMIInternalApplication)) arg1=i:0
    arg2=s:qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml
  (same for group 1 / SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml)
  ```
  The earlier empty `arg0=s:` was the HMI's own empty ClientId; the explicit
  descriptor fixes the wire guest script.
* CarInfo clock data is valid: `NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1`.
* SettingsSharedMemory temperature is written:
  `NAC_SETTINGS_SHM state=write shmid=0 avail=0 temp=185 old_avail=0 old_temp=0`
  (18.5 °C, available, at the real offsets 1392/1396).
* The stock WHD sidebar GroupLoaders are real and visible:
  ```
  NAC_RT_GROUP loader=0x17098f8 tag=row visibility=1 group=0x20900f8
    item=0x20927e0 item_vis=1 opacity=1.00 size=150x85
  ```
  The second Row child (geolocation) is `group=nil item=nil` (expected).
  Climate/navigation Column GroupLoaders are `visibility=1 group=nil item=nil`.

## Exact blocker

The temperature group item exists, is visible, opacity 1 and 150x85, but its
`QQuickItem::window()` is a different window from the WHD sidebar window
reported by `WindowManager::attach` (the bridge's sidebar grab/composite uses
the attach window). The group item therefore never enters the sidebar pixels;
the top 86 px stays black. The clock group is not in the L/R
`LWHDScreenUILogicZ5.qml` at all: it lives in the 800x55 center
`ScreenUILogicZ5.qml` status bar, which this bridge does not show (it shows only
`STATUSBAR_LEFT`/`STATUSBAR_RIGHT`).

Attempting to repair this by `QQuickItem::setParentItem` on the group item and
grabbing the sidebars after attach crashed the HMI:
`evidence/m5-20261126-222757/`:
```
Exception: Crash in HMIInternalAppl<2058>, thread 2679, signal 11,
  pc 76e9301c, lr 34f9fdb0
ovip-sys-hmi-uifwkappprocess.service: main process exited, code=dumped, status=11/SEGV
```
That experiment is not kept. The stable 0-failed PASS is this directory
(`evidence/m5-20261126-221017/`).

## Next concrete fix

Either parent/attach the loaded group QQuickItem into the WHD sidebar
QQuickWindow (not the main/status-line window) before the sidebar grab, or show
the real center `ScreenUILogicZ5` status-bar screen and capture it. The data
providers and stock group QML are already live; no replacement UI is needed.
