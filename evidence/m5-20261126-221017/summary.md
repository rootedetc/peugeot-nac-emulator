# W5 full-OS boot 20261126-221017

- result: **PASS**
- stopped: `report-done+frame` after 125s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-dib5w_os`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261126-221017/console.log`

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
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-221017/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-221017/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-221017/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-221017/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-221017/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-221017/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1030 signal=6 pc=350eba30 lr=350eb9f8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x15a6490 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1596c30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15e5250 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x161eb58 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1628950 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x162bc98 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x161b668 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x162d050 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1632b58 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1633958 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1638cc0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1650868 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x16f1450 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1670cd0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1fc6020 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1fc65e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1fc8830 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1fd0580 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2092618 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x208d268 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2090c20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x208de28 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
