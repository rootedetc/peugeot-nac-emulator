# W5 full-OS boot 20261125-004946

- result: **PASS**
- stopped: `report-done+frame` after 109s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-5pjl640v`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004946/console.log`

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
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004946/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004946/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004946/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004946/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004946/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-004946/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x18573c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1860ce8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x18b0138 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x18e5a30 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x18e8dc0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x18ebb10 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x18ed918 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x18f0438 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x18f1aa0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x18f9d80 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x18f7780 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1910330 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x19ae3d0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x19a3648 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2284258 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2284f98 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2287bc8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2284ce0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2350b48 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x234bf58 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x234ecd0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x234e480 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
