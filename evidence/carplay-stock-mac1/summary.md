# W5 full-OS boot 20261127-224719

- result: **PASS**
- stopped: `report-done+frame` after 73s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-ywhl4gnw`
- console: `evidence/carplay-stock-mac1/console.log`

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
- frames: 7 (29030540 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/carplay-stock-mac1/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/carplay-stock-mac1/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/carplay-stock-mac1/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/carplay-stock-mac1/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/carplay-stock-mac1/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/carplay-stock-mac1/frame-1920x720-seq6-seq6.png`
- non-black frames: 6

## Crashes

- `sem_cfg` pid=1082 signal=6 pc=353e96d0 lr=353dd7ac

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x365530 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x3672d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x3f1e90 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x3c0e28 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x3f9898 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x3fabe0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x3fca40 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4008c8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x3fd458 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x4048e8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x407098 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x41f998 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x4bc368 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x4b3c88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb1d358 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xb233f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb1c850 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xb22730 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe56168 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xe52138 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe54ef0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe54ca8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
