# W5 full-OS boot 20261129-195140

- result: **PASS**
- stopped: `report-done+frame` after 102s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-status/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-2j2y96py`
- console: `evidence/statusline-fleet-layout23/console.log`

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
- frames: 6 (24883620 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/statusline-fleet-layout23/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-fleet-layout23/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/statusline-fleet-layout23/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-fleet-layout23/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-fleet-layout23/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-fleet-layout23/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## Crashes

- `sem_cfg` pid=1180 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xbc85c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xbc2b88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc073e8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc412e8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc4b6a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc48ff8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xc501c8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc52c38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc554f8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc51c18 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc5c588 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc71d08 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xd11b08 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xce8e08 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15ebdc0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x15e6488 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15e9478 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x15e8bf8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16b5368 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x16b4880 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16af5d8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x16b4010 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
