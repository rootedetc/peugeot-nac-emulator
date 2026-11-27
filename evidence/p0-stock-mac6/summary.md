# W5 full-OS boot 20261127-213543

- result: **PASS**
- stopped: `report-done+frame` after 105s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-2n72whq_`
- console: `evidence/p0-stock-mac6/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 4
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `dlt.service` active=failed sub=failed
- `nac-broker.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 4 (16588880 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/p0-stock-mac6/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/p0-stock-mac6/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/p0-stock-mac6/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/p0-stock-mac6/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/p0-stock-mac6/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/p0-stock-mac6/frame-1920x720-seq3-seq3.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1085 signal=6 pc=350eba30 lr=350eb9f8
- `sh` pid=1077 signal=6 pc=3500c3fc lr=0003e9fc
- `sh` pid=2570 signal=6 pc=3502f988 lr=0001564c
- `sh` pid=9796 signal=6 pc=3500c400 lr=0003e9fc

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xedee68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xed4260 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf61a38 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf2bd68 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xf64ef8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf65bb0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xf66118 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd59b50 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd5a0c0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xd5b4d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf86e18 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf97a08 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x10215c0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xff2a90 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x167ca60 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1010fb0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x167d7e8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x167d7b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x198fca8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x19891f0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x198c798 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x198d1d0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
