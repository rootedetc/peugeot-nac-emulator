# W5 full-OS boot 20261125-004600

- result: **PASS**
- stopped: `report-done+frame` after 110s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-jl8bfdo5`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004600/console.log`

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
- frames: 7 (29030540 bytes)
- first seq: 0, last seq: 6
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004600/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004600/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004600/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004600/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004600/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004600/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1029 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc18af0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc149f8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc9aae8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc64a38 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc91fe0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc9e948 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xca3370 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xca5568 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xca7070 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc9e5b8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xcb4500 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xcbf058 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xd5c760 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xd5cbb8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x163f1b0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xd53378 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x163de68 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x163dec0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1706780 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x16ffcc8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1703290 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1702240 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
