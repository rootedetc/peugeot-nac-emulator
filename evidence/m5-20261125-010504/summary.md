# W5 full-OS boot 20261125-010504

- result: **PASS**
- stopped: `report-done+frame` after 111s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-m0450mn2`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010504/console.log`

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
- frames: 4 (16588880 bytes)
- first seq: 0, last seq: 3
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010504/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010504/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010504/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010504/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010504/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261125-010504/frame-1920x720-seq3-seq3.png`
- non-black frames: 3

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xcf23c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xcfa930 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd818a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd7e688 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xd82b88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd8c568 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xd88fb8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd866c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd905e0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xd8abc8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd9b1a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xdab808 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xdcc2c0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xe41118 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x171f258 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1725238 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1722218 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x171e7d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17ec2f8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x17eb198 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17ea190 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x17e8ab0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
