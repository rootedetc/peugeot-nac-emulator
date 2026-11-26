# W5 full-OS boot 20261125-010230

- result: **PASS**
- stopped: `report-done+frame` after 114s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-62jf_0mh`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010230/console.log`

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
- frames: 5 (20736100 bytes)
- first seq: 0, last seq: 4
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010230/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010230/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010230/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010230/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010230/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010230/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1b783c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b80930 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c06bb8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c002c8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1bfc2a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c121b0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1c0aee8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c11e88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c14be8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1c15ac8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c208d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c31730 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1cab8a0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1cc27a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x25a5bf0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x25ab1e8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x25a4d08 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x25b0350 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x26724b0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x266d010 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x266d7a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x266f358 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
