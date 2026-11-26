# W5 full-OS boot 20261125-001322

- result: **PASS**
- stopped: `report-done+frame` after 96s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-jyuibmv1`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-001322/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 7 (29030540 bytes)
- first seq: 0, last seq: 6
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-001322/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-001322/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-001322/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-001322/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-001322/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-001322/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1030 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x195a3c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19640f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19a7ce8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19a80d8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x19ec1e8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19ee4d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19f0e18 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19ef8c8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x19efd78 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a006e0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a0a288 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1a93c20 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1aaf5b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x238b6f0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1aa20a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2388988 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x23899a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2452510 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2451620 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2450a78 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
