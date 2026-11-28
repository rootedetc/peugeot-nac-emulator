# W5 full-OS boot 20261128-222409

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-diz27znm`
- console: `evidence/statusline-b4-layout13b-retry/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 1
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 9 (37325400 bytes)
- first seq: 0, last seq: 8
- first PPM: `evidence/statusline-b4-layout13b-retry/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout13b-retry/frame-last-1920x720-seq8.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout13b-retry/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout13b-retry/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout13b-retry/frame-1920x720-seq7-seq7.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout13b-retry/frame-1920x720-seq7-seq7.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1242 signal=6 pc=353f3f58 lr=353de878

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x10e7530 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x10f3f80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1179b40 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1179d30 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x117cab8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x117a198 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1171160 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1180c20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x117f588 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1184a50 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1192258 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x11a2340 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1214068 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x11c1b18 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x126ff30 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1213ac0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x126e048 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x18a5ee0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1bdc8d0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1bd5430 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1bd93d8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1bd8060 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing visible clock or temperature group on the shared window
