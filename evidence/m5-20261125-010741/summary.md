# W5 full-OS boot 20261125-010741

- result: **PASS**
- stopped: `report-done+frame` after 125s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-hk1owwon`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010741/console.log`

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
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010741/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010741/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010741/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010741/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010741/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010741/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1029 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1e743c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e7c930 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f03900 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1efbf18 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1f051c8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f079a8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1f0e138 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f0dc30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f0f1f0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1f0eda0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f1cfb8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f2d5d0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1fc9a88 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1fa69f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x28a7030 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x28a7b58 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x28a48a0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x28ac648 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x296e5a0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x296d440 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x296ad90 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2969560 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
