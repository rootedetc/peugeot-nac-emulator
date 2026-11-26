# W5 full-OS boot 20261125-011041

- result: **PASS**
- stopped: `report-done+frame` after 119s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-5wfgxmj_`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-011041/console.log`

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
- frames: 5 (20736100 bytes)
- first seq: 0, last seq: 4
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-011041/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-011041/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-011041/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-011041/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-011041/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-011041/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1030 signal=6 pc=350eba30 lr=350eb9f8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1295af0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x12918f8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1318018 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x12d68c0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x131a098 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1323dd0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1320728 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1320b20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x131f1a8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1326580 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x132b4a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1342ba0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x13bed70 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x13d2c70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1cbbd20 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x13df220 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1cb6c10 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1cbaf28 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1d83448 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1d7dfa8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1d81340 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1d81c40 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
