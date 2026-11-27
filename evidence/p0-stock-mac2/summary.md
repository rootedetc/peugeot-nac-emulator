# W5 full-OS boot 20261127-212407

- result: **PARTIAL**
- stopped: `report-done+frame` after 119s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-tp7a0hvl`
- console: `evidence/p0-stock-mac2/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 6
- names: org.freedesktop.DBus=1, org.ovip.uifwk=0, org.ovip.uifwk.hmilc=0, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `nac-broker.service` active=failed sub=failed
- `ovip-sys-hmi-uifwkmasterprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 6 (24883320 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/p0-stock-mac2/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/p0-stock-mac2/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/p0-stock-mac2/frame-1920x720-seq3-seq3.ppm`
- non-black 1920x720 PNG: `evidence/p0-stock-mac2/frame-1920x720-seq3-seq3.png`
- last non-black 1920x720 PPM: `evidence/p0-stock-mac2/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/p0-stock-mac2/frame-1920x720-seq5-seq5.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1083 signal=6 pc=3540fbbc lr=353ded9c
- `ApplicationFwkC` pid=1118 signal=6 pc=363a8e88 lr=741a403c
- `UIFwkMasterProc` pid=2880 signal=6 pc=34ff0f94 lr=35e8672c
- `sh` pid=10934 signal=6 pc=00041424 lr=0004455c
- `sh` pid=3689 signal=6 pc=3502f988 lr=0001564c
- `sh` pid=10867 signal=6 pc=3502f988 lr=0001564c

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15fe798 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x16941c0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1746468 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1726a58 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1db4668 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1daddb8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1daf4b0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1db0400 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1e485b0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- D-Bus name not owned: org.ovip.uifwk
- UIFwkMasterProcess not running
