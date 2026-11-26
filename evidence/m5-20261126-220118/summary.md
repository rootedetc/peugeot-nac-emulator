# W5 full-OS boot 20261126-220118

- result: **PASS**
- stopped: `report-done+frame` after 124s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-l7co5aa4`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261126-220118/console.log`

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
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-220118/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-220118/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-220118/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-220118/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-220118/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-220118/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x203a2b0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2037a38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2086458 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20b6840 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x20bdb40 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20c1748 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x20c86f8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20c8560 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20c9198 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x20cc148 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20d7628 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20e7a08 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x2164eb8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x217cd60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x21a1d88 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x21a1cd8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2a5e748 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2a61c58 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2b29470 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2b21fd0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2b26128 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2b25ca0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
