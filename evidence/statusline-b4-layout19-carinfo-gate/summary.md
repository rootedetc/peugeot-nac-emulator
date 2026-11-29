# W5 full-OS boot 20261129-105932

- result: **PASS**
- stopped: `report-done+statusbar-frame` after 120s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-z6olvl7f`
- console: `evidence/statusline-b4-layout19-carinfo-gate/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 0
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 4 (16589180 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-b4-layout19-carinfo-gate/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout19-carinfo-gate/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout19-carinfo-gate/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout19-carinfo-gate/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout19-carinfo-gate/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout19-carinfo-gate/frame-1920x720-seq3-seq3.png`
- non-black frames: 2

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x12b5b20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x12b3090 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x13358c8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x13304e0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x133a230 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x133bee0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x132d6a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x133dfb8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1342598 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1345a78 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x134af08 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1360ea0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x13e9108 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x13e2e70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1430bb8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1431ca0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a63380 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1a65948 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a63c50 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1afb410 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1afd5b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1afbbc8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
