# W5 full-OS boot 20261126-005309

- result: **PASS**
- stopped: `report-done+frame` after 132s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-wdbhpuqp`
- console: `evidence/w6-stock-stable/console.log`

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
- first PPM: `evidence/w6-stock-stable/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-stable/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-stable/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-stable/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-stable/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-stable/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1030 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xdf81c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xdf5978 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe39878 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe7bb40 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xe71e60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe85d90 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xe828b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe83ec8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe86ac0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xe8a5d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe94dd8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xea5488 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xe9e140 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xf35258 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x181ed20 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1819140 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x18187d0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x181de70 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x18e7470 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x18e0250 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x18e3a28 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x18e49e8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
