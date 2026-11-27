# W5 full-OS boot 20261127-213007

- result: **PASS**
- stopped: `report-done+frame` after 96s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-zlfi1k2v`
- console: `evidence/p0-stock-mac4/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `nac-broker.service` active=failed sub=failed
- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 5 (20736100 bytes)
- first seq: 0, last seq: 4
- first PPM: `evidence/p0-stock-mac4/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/p0-stock-mac4/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `evidence/p0-stock-mac4/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/p0-stock-mac4/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/p0-stock-mac4/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `evidence/p0-stock-mac4/frame-1920x720-seq4-seq4.png`
- non-black frames: 4

## Crashes

- `sem_cfg` pid=1096 signal=6 pc=354206a8 lr=353c8ee0
- `busybox` pid=10099 signal=6 pc=34f5023c lr=34f42d9c
- `sh` pid=2740 signal=6 pc=3500c3fc lr=0003e9fc

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x113be68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x113a118 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1187bc0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1188f98 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x11b5fb0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x11c8de0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x11c5318 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x11c7d18 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x11c6f60 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x11c7868 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x11ccfd8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x11e7c50 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1287b80 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1288368 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x18e5890 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x18e6698 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x18eb2a0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x18e4c20 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1bfce58 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1bf6388 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1bfb6f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1bfbe20 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
