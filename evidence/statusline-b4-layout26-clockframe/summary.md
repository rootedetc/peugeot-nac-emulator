# W5 full-OS boot 20261129-223612

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/fleet2-status-signal/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-y1eg2o9a`
- console: `evidence/statusline-b4-layout26-clockframe/console.log`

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
- frames: 6 (24883860 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/statusline-b4-layout26-clockframe/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout26-clockframe/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout26-clockframe/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout26-clockframe/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout26-clockframe/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout26-clockframe/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## Crashes

- `sem_cfg` pid=1181 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xba55c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb9fb88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc1f818 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc24fa0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc28658 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc2b4c0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xc1bf30 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc2e1e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc31330 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc33710 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc3f658 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc4ff00 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xc48bb8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xcddc58 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15ca050 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x15ca6a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15c7cb0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x15c80a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1691818 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x168a9e0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x168bd78 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x168eb00 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing visible clock or temperature group on the shared window
