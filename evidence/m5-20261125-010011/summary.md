# W5 full-OS boot 20261125-010011

- result: **PASS**
- stopped: `report-done+frame` after 113s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-nfljg3zj`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010011/console.log`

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
- frames: 6 (24883320 bytes)
- first seq: 0, last seq: 5
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010011/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010011/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010011/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010011/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010011/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010011/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x3f33c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x3fc990 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x481b48 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x44acf0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x485928 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x48d690 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x489770 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x488858 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x48e1f8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x48fb78 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x496540 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4abcf0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x54af80 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x53c328 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe25e70 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xe1fa38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe23078 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xe25d38 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xeed488 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xeec328 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xee9d88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xee8338 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
