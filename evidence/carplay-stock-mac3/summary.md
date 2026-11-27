# W5 full-OS boot 20261127-225030

- result: **PARTIAL**
- stopped: `report-done` after 228s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-gw1mnnou`
- console: `evidence/carplay-stock-mac3/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 5
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `dlt.service` active=failed sub=failed
- `node-startup-controller.service` active=failed sub=failed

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

- `node-startup-co` pid=1097 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1082 signal=6 pc=34f5863c lr=34f45c58
- `sh` pid=1074 signal=6 pc=3500c3fc lr=0003e9fc
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
src/cortex_elf.c: cannot read file

Read : 0 MB   ==> 31.82%   
                                                                               
Compressed 61440 bytes into 19552 bytes ==> 31.82%
Time has been changed

Read : 75 MB   ==> 5.73%   
                                                                               
Compressed 79241216 bytes into 4538041 bytes ==> 5.73%
Time has been changed
Time has been changed
[ 1755.955345] Exception: Crash in sem_dm_server` pid=7858 signal=6 pc=00092704 lr=000138b8
- `sem_dm_server` pid=7858 signal=6 pc=00092704 lr=000138b8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x19c5490 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19b5bb0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a0e958 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a3e2d8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1a47c68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a49008 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1a3a958 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1842c90 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1842660 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1843500 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a638e8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a74090 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1a56e18 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1b03788 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x215fcc0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1af67c8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2163358 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x21631b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2199698 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x21fcd60 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x21fbcf0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x21fac38 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- D-Bus name not owned: org.genivi.NodeStateManager
- NAC_RT_STREAM_CONNECTED missing from the console
- NACF stream never connected on port 5555
