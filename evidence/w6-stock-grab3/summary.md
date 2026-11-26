# W5 full-OS boot 20261126-004408

- result: **PASS**
- stopped: `report-done+frame` after 126s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-ffpum6zv`
- console: `evidence/w6-stock-grab3/console.log`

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
- first PPM: `evidence/w6-stock-grab3/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-grab3/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-grab3/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-grab3/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-grab3/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-grab3/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## Crashes

- `sem_cfg` pid=1028 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xbfb1c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xbf0260 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc78c48 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc77038 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc7f2f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc84858 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xc8b758 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc84028 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc89aa0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc8a2f8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc8f480 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xca8300 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xd47fd8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xd38a30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd78a28 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xd789f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd43bd8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1621a00 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16ea748 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x16e3b88 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16e4d50 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x16e79e0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
