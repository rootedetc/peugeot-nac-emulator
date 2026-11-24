# W5 full-OS boot 20261125-003300

- result: **PASS**
- stopped: `report-done+frame` after 108s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-l644wxmz`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-003300/console.log`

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
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-003300/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-003300/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-003300/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-003300/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-003300/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-003300/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1030 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1f553c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f5ece8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1fad800 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1fdd1f0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1fd9908 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1feee28 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1fec180 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1feeca0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1fee278 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1fefa38 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1ff5890 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x200e1f8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x209e488 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x200e388 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2987f10 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2981d58 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x29821d0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x298d2d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2a4eff8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2a4a070 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2a4d1f8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2a4be08 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
