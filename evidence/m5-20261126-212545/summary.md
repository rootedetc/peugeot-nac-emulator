# W5 full-OS boot 20261126-212545

- result: **PASS**
- stopped: `report-done+frame` after 134s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-t1i4z_3b`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212545/console.log`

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
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212545/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212545/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212545/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212545/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212545/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-212545/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1027 signal=6 pc=350eba30 lr=350eb9f8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1c212b0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c16218 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1ca3cd8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c6dd58 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1c9b578 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1caf600 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1ca9ae0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1cacad0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1cb35e8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1cb3348 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1cb8b30 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1cce728 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1d4dc98 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1d4db68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2648dd0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2649778 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2646150 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2646c20 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x27104c0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2709020 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1d7c5a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x270dcc0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
