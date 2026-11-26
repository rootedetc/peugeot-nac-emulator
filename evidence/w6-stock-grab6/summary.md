# W5 full-OS boot 20261126-011226

- result: **PASS**
- stopped: `report-done+frame` after 138s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-chej65qc`
- console: `evidence/w6-stock-grab6/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 2
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 5 (20736100 bytes)
- first seq: 0, last seq: 4
- first PPM: `evidence/w6-stock-grab6/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-grab6/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-grab6/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-grab6/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-grab6/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-grab6/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1029 signal=6 pc=350eba30 lr=350eb9f8
- `HMIInternalAppl` pid=2320 signal=6 pc=34f9eb9c lr=34fa2714

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x19f8118 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19f4988 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a7aa28 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a72a90 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1a7ca40 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a71438 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1a81980 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a82448 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a866a0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1a82730 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a8b898 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1aa3d58 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1b34b60 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1b3ab48 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x241fb40 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1b5c6c8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x241d288 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2419b68 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x24e6850 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x24e01f0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x24e5938 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x24e5338 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)
