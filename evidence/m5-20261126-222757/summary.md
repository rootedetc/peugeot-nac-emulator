# W5 full-OS boot 20261126-222757

- result: **PASS**
- stopped: `report-done+frame` after 138s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-kjrbpr2q`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261126-222757/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 1
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 6 (24883320 bytes)
- first seq: 0, last seq: 5
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-222757/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-222757/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-222757/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-222757/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-222757/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-222757/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## Crashes

- `HMIInternalAppl` pid=2058 signal=11 pc=76e9301c lr=34f9fdb0

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1f52490 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1dd8ed0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1fd1eb8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f9b3f8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1fd4790 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1fd4488 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1fd9fd8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1fd8450 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1fdfb18 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1fde930 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1febfa0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1ffc650 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x2091da0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x2092850 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x29700e8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2976238 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x296ff70 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x29741d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2a3e570 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2a37348 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2a3b780 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2a3bbc0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)
