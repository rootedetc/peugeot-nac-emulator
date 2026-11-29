# W5 full-OS boot 20261129-105317

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-upkl5xtu`
- console: `evidence/statusline-b4-layout18-owner/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 4 (16589300 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-b4-layout18-owner/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout18-owner/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout18-owner/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout18-owner/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout18-owner/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout18-owner/frame-1920x720-seq3-seq3.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1229 signal=6 pc=0000a38c lr=34f4f9e8
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
Time has been changed
bluetooth.service holdoff time over, scheduling restart.

Read : 0 MB   ==> 30.06%   
                                                                               
Compressed 61440 bytes into 18467 bytes ==> 30.06%

Read : 90 MB   ==> 4.92%   
                                                                               
Compressed 95281152 bytes into 4685235 bytes ==> 4.92%
Time has been changed
[ 1715.618543] Exception: Crash in sem_dm_server` pid=7838 signal=6 pc=350eee94 lr=350eee84
- `sem_dm_server` pid=7838 signal=6 pc=350eee94 lr=350eee84

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xa88d30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xa949c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb18390 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb18e18 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xb0f418 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb1cc68 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xb20bd0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb12788 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb21e28 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xb24c90 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb2d0f8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb42a80 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xbc0fb8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xbd8c30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc128b8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xc138e8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc11a38 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x12480d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x15794a0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1572668 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1575960 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1577ca8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- D-Bus name not owned: org.genivi.NodeStateManager
- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
