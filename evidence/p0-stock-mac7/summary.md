# W5 full-OS boot 20261127-213744

- result: **PASS**
- stopped: `report-done+frame` after 82s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-zx2smuko`
- console: `evidence/p0-stock-mac7/console.log`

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
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 4 (16588880 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/p0-stock-mac7/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/p0-stock-mac7/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/p0-stock-mac7/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/p0-stock-mac7/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/p0-stock-mac7/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/p0-stock-mac7/frame-1920x720-seq3-seq3.png`
- non-black frames: 2

## Crashes

- `sem_cfg` pid=1085 signal=6 pc=354206a8 lr=353c8ee0

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xa7f0e8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xa7ab78 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xacad30 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xacb000 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xb026c8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xaf9138 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xb031f8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb08240 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb0b618 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xb13680 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb19988 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb29c50 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xbc4548 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xbc8218 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xbf94c0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xbf6a08 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x122c1f0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x122cd48 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x12c8d38 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x12c3a60 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x12c5a60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x12c6c60 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
