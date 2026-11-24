# W5 full-OS boot 20261125-004333

- result: **PASS**
- stopped: `report-done+frame` after 105s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-4ht17pgv`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004333/console.log`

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
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004333/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004333/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004333/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004333/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004333/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004333/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xfba3c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xfc2930 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1046930 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1042240 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x103e768 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1054dc0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x104c870 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1052730 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1052ad8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1055ce8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x105c9d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1073338 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x11093b0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x10e8890 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19e7f70 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x19e9520 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19e7348 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x19ec5b8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1ab4308 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1ab35e8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1ab2530 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1ab1218 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
