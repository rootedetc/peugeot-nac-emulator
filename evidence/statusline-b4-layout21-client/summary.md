# W5 full-OS boot 20261129-173234

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-6ubb9vrz`
- console: `evidence/statusline-b4-layout21-client/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 3
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 3 (12442080 bytes)
- first seq: 0, last seq: 2
- first PPM: `evidence/statusline-b4-layout21-client/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout21-client/frame-last-1920x720-seq2.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout21-client/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout21-client/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout21-client/frame-1920x720-seq2-seq2.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout21-client/frame-1920x720-seq2-seq2.png`
- non-black frames: 2

## Crashes

- `sem_cfg` pid=1328 signal=6 pc=35584f6c lr=34f4f8c0
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 

Read : 93 MB   ==> 4.89%   
                                                                               
Compressed 98025472 bytes into 4795654 bytes ==> 4.89%
src/cortex_elf.c: cannot read file

Read : 0 MB   ==> 30.07%   
                                                                               
Compressed 61440 bytes into 18472 bytes ==> 30.07%
Time has been changed
Time has been changed
Time has been changed
Time has been changed
[ 2095.612289] Exception: Crash in sem_dm_server` pid=8065 signal=6 pc=00092704 lr=000138b8
- `sem_dm_server` pid=8065 signal=6 pc=00092704 lr=000138b8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x85c580 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x855970 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x8a4df0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x8d4408 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x8d2f18 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x8de418 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x8dedb0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x8e4d80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x8e7e58 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x8e8b68 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x8f4998 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x905088 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x924f18 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x994a50 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x9d3bd8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x9d3b50 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x100c290 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1009270 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x133ce98 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x13363e0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1338a70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1339e50 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
