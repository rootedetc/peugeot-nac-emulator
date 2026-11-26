# W5 full-OS boot 20261126-210638

- result: **PASS**
- stopped: `report-done+frame` after 127s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-hk0_wil_`
- console: `evidence/w6-stock-stable3/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 6 (24883320 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/w6-stock-stable3/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-stable3/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-stable3/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-stable3/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-stable3/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-stable3/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## Crashes

- `sem_cfg` pid=1027 signal=6 pc=353f3f58 lr=353de878

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x2028e68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2026900 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2074948 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2075120 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x20ae5f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20b1600 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x20b38b8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20b4970 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20b3250 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x20ba7b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20be790 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20d6478 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x216bd18 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x216ce78 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2a4b528 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2a4c530 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2a515b8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2a4f1c8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2b18560 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2b110c0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2b12e10 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2b15ce8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
