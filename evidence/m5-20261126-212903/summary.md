# W5 full-OS boot 20261126-212903

- result: **PASS**
- stopped: `report-done+frame` after 129s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-yr20qzob`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212903/console.log`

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
- frames: 6 (24883320 bytes)
- first seq: 0, last seq: 5
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212903/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212903/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212903/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212903/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212903/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212903/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## Crashes

- `sem_cfg` pid=1049 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x17ff1c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x17fc978 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x184b2b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1882118 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1885a48 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x188cec0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x187a120 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x188d538 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x188bfd0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1890b08 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1894a38 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x18a6c90 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1941720 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x194a3c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2221740 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x22224f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2226be0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2220db8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x22eeae0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x22e7ca8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x22e9608 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x22f32a8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
