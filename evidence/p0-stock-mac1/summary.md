# W5 full-OS boot 20261127-210458

- result: **PARTIAL**
- stopped: `report-done` after 255s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-l_h5nl5g`
- console: `evidence/p0-stock-mac1/console.log`

## Required markers

- report done: True
- failed units: 3
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 8
- names: org.freedesktop.DBus=1, org.ovip.uifwk=0, org.ovip.uifwk.hmilc=0, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `nac-broker.service` active=failed sub=failed
- `node-startup-controller.service` active=failed sub=failed
- `ovip-sys-hmi-uifwkmasterprocess.service` active=failed sub=failed

## NACF stream

- connected: False
- frames: 0 (0 bytes)
- first seq: None, last seq: None
- first PPM: `None`
- last 1920x720 PPM: `None`
- non-black 1920x720 PPM: `None`
- non-black 1920x720 PNG: `None`
- last non-black 1920x720 PPM: `None`
- last non-black 1920x720 PNG: `None`
- non-black frames: 0

## Crashes

- `ApplicationFwkC` pid=1109 signal=6 pc=35e21f04 lr=35e2225c
- `sem_cfg` pid=1075 signal=6 pc=34f59910 lr=34f46de0
- `node-startup-co` pid=1093 signal=11 pc=3552aac8 lr=3552a938
- `UIFwkMasterProc` pid=2668 signal=6 pc=34f58c80 lr=34f49434
- `sh` pid=3556 signal=6 pc=3500c3fc lr=0003e9fc
- `sleep` pid=10540 signal=6 pc=3500c928 lr=000109f8
- `pers_admin_svc` pid=2056 signal=6 pc=350314d0 lr=350314c4
- `ApplicationFwkC` pid=6877 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1ac5540 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1b566f0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1bf2b00 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1bf3038 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x227b7d8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2276920 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2278800 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2278da8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x230d2d0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- D-Bus name not owned: org.ovip.uifwk
- UIFwkMasterProcess not running
- NAC_RT_STREAM_CONNECTED missing from the console
- NACF stream never connected on port 5555
