# W5 full-OS boot 20261125-234125

- result: **PASS**
- stopped: `report-done+frame` after 132s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-xpykswtb`
- console: `evidence/w6-stock-probe3/console.log`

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
- frames: 7 (29030540 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/w6-stock-probe3/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-probe3/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-probe3/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-probe3/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-probe3/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-probe3/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1029 signal=6 pc=350eba30 lr=350eb9f8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x192a2b0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x191f218 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1976020 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19a6720 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x19af320 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19b2c18 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x19b5118 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19b5da0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19b8eb8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x19b6f58 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19c6f50 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19d6e90 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1a6cbf8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x19f7db8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2352358 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x234d070 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x234e650 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x234e228 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x24199d8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2410e68 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2415518 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2416e90 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
