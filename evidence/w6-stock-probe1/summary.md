# W5 full-OS boot 20261125-233222

- result: **PASS**
- stopped: `report-done+frame` after 129s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-y3v8f29_`
- console: `evidence/w6-stock-probe1/console.log`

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
- first PPM: `evidence/w6-stock-probe1/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-probe1/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-probe1/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-probe1/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-probe1/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-probe1/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xd653c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd64b08 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xdbcf30 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xdbd2a8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xdf5f78 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xdf8690 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xdf5b50 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xdfd668 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xdfdeb0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xe028d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe06050 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe1eae0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xeb4c48 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xeae6d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1799240 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x16d5d90 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x17971b8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1797d10 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x18609a8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x185b420 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x185f808 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x185d500 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
