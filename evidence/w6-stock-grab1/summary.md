# W5 full-OS boot 20261126-003821

- result: **PASS**
- stopped: `report-done+frame` after 123s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-dgo15oa1`
- console: `evidence/w6-stock-grab1/console.log`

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
- first PPM: `evidence/w6-stock-grab1/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-grab1/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-grab1/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-grab1/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-grab1/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-grab1/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1026 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1dc6b20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1dc21b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e490d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e125a8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1e4a050 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e541a8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1e543b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e51ca0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e56e08 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1e58138 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e63538 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e73830 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1f09b68 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1f0c408 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x27ee0f0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x27e7150 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x27e9f18 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x27ecf78 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x28b5ab8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x28b0708 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x28b1590 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x28b21a0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
