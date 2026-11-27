# W5 full-OS boot 20261127-224857

- result: **PASS**
- stopped: `report-done+frame` after 76s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-h06zel64`
- console: `evidence/carplay-stock-mac2/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 3
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `dlt.service` active=failed sub=failed
- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 6 (24883320 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/carplay-stock-mac2/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/carplay-stock-mac2/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/carplay-stock-mac2/frame-1920x720-seq4-seq4.ppm`
- non-black 1920x720 PNG: `evidence/carplay-stock-mac2/frame-1920x720-seq4-seq4.png`
- last non-black 1920x720 PPM: `evidence/carplay-stock-mac2/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/carplay-stock-mac2/frame-1920x720-seq5-seq5.png`
- non-black frames: 2

## Crashes

- `node-startup-co` pid=1101 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1086 signal=6 pc=34f58c84 lr=34f48db4
- `sh` pid=1078 signal=6 pc=3500c3fc lr=0003e9fc

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x6f4e68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x6f29b0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x7370e0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x741a80 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x770020 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x56fd50 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x574658 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x56f6e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x5771c8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x5763e8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x79c2d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x7ad738 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x835ab0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x829ba0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe92810 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xe91bf0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe92150 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xe97968 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe95e50 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xf2ee28 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf32be0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf31860 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
