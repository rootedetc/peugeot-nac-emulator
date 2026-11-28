# W5 full-OS boot 20261128-214513

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 241s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-euowbq98`
- console: `evidence/statusline-b4-layout9-geometry/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 2
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 6 (24883740 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/statusline-b4-layout9-geometry/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout9-geometry/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout9-geometry/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout9-geometry/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout9-geometry/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout9-geometry/frame-1920x720-seq5-seq5.png`
- non-black frames: 5

## Crashes

- `node-startup-co` pid=1255 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1238 signal=6 pc=353ccee8 lr=354206d4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1538e68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x13c2f10 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1585180 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x15b4f70 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x15bda80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15be5b8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x15c0470 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x15c3738 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15c8468 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x15c8820 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x15cc448 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x15e4e38 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1674f38 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1667380 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x16b31a8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x16b4d38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x16b4170 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x16b3008 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x201f700 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x20188c8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x201dc40 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x201cb58 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing visible clock or temperature group on the shared window
