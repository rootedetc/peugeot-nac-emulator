# W5 full-OS boot 20261127-213223

- result: **PASS**
- stopped: `report-done+frame` after 105s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-zzn26ckx`
- console: `evidence/p0-stock-mac5/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 4
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `nac-broker.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 5 (20736100 bytes)
- first seq: 0, last seq: 4
- first PPM: `evidence/p0-stock-mac5/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/p0-stock-mac5/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `evidence/p0-stock-mac5/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/p0-stock-mac5/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/p0-stock-mac5/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `evidence/p0-stock-mac5/frame-1920x720-seq4-seq4.png`
- non-black frames: 4

## Crashes

- `sem_cfg` pid=1106 signal=6 pc=35039448 lr=35039a8c
- `cat` pid=9621 signal=6 pc=3504aee8 lr=35144158
- `sh` pid=9518 signal=6 pc=3502f988 lr=0001564c
- `sh` pid=2925 signal=6 pc=3502f988 lr=0001564c

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x41cd30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x428b98 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x477178 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4a6fc8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x4a6170 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x4b1c30 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x4b3670 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4b5670 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x4b62b0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x4c06d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4be938 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4d7340 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x577ca8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x56c660 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x5a63f8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x5a3b00 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x5a5678 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xbdc078 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf0d3f0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xf05f28 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf0b6e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf11da8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
