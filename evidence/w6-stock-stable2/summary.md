# W5 full-OS boot 20261126-011510

- result: **PASS**
- stopped: `report-done+frame` after 123s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-pod3fi18`
- console: `evidence/w6-stock-stable2/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 7 (29030540 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/w6-stock-stable2/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-stable2/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-stable2/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-stable2/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-stable2/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-stable2/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xb4eb20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb4bac8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xbd0f78 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xbd07f8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xbd4b08 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xbdc600 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xbd92a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xbd7c10 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xbe07e8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xbe0338 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xbeb228 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xbfb700 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xc74be0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xc6b148 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1570d58 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1575fb8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1573100 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x15730a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x163d288 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1638120 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1637160 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x163bc60 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
