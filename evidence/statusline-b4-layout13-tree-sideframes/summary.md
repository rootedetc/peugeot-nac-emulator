# W5 full-OS boot 20261128-222002

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-kiooh6k4`
- console: `evidence/statusline-b4-layout13-tree-sideframes/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: False/False
- compose frames: 1
- crashes: 5
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `dlt.service` active=failed sub=failed
- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 1 (4147640 bytes)
- first seq: 0, last seq: 0
- first PPM: `evidence/statusline-b4-layout13-tree-sideframes/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout13-tree-sideframes/frame-last-1920x720-seq0.ppm`
- non-black 1920x720 PPM: `None`
- non-black 1920x720 PNG: `None`
- last non-black 1920x720 PPM: `None`
- last non-black 1920x720 PNG: `None`
- non-black frames: 0

## Crashes

- `node-startup-co` pid=1259 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1245 signal=6 pc=353dc184 lr=0000a210
- `sh` pid=1234 signal=6 pc=3500c3fc lr=0003e9fc
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
src/cortex_elf.c: cannot read file
src/cortex_elf.c: cannot read file
Time has been changed

Read : 0 MB   ==> 31.67%   
                                                                               
Compressed 61440 bytes into 19461 bytes ==> 31.67%
NAC_FULLOS_MOCK_READY unit=nac-mock-vehicle.service marker=NAC_MOCK_VEHICLE_READY line=-
Time has been changed

Read : 96 MB   ==> 5.81%   
                                                                               
Compressed 100728832 bytes into 5844912 bytes ==> 5.80%
[ 1546.036383] Exception: Crash in sem_dm_server` pid=8036 signal=6 pc=34fe36fc lr=34fe51dc
- `sem_dm_server` pid=8036 signal=6 pc=34fe36fc lr=34fe51dc

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1932e68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x192fb78 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19b43c0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x197f320 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x19ad138 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19b9f78 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x19ac3f0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17b3160 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x17ae8b8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x17ad4b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19dae38 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19e4e68 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1a4d590 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1a48310 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20d15f0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1a673b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20d4260 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x20d3390 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- NACF stream connected but no non-black 1920x720 frame (frames=1)
- B4 NO_CLAIM (statusbar-frame-timeout): missing shared-layout marker
- stock status bars not attached (LW/RW markers)
