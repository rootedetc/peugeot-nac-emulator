# W5 full-OS boot 20261128-215230

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-b67uz3q5`
- console: `evidence/statusline-b4-layout10-content-reset/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/False
- compose frames: 1
- crashes: 3
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 2 (8294860 bytes)
- first seq: 0, last seq: 1
- first PPM: `evidence/statusline-b4-layout10-content-reset/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout10-content-reset/frame-last-1920x720-seq1.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout10-content-reset/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout10-content-reset/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout10-content-reset/frame-1920x720-seq1-seq1.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout10-content-reset/frame-1920x720-seq1-seq1.png`
- non-black frames: 1

## Crashes

- `sem_cfg` pid=1254 signal=6 pc=35584f6c lr=34f4f8c0
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
src/cortex_elf.c: cannot read file
src/cortex_elf.c: cannot read file
Time has been changed

Read : 93 MB   ==> 4.89%   
                                                                               
Compressed 98402304 bytes into 4807127 bytes ==> 4.89%
Time has been changed

Read : 0 MB   ==> 29.80%   
                                                                               
Compressed 61440 bytes into 18310 bytes ==> 29.80%
[ 1525.991127] Exception: Crash in sem_dm_server` pid=7836 signal=6 pc=350eba30 lr=350eb9f8
- `sem_dm_server` pid=7836 signal=6 pc=350eba30 lr=350eb9f8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xa0bd90 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xa17dd8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xa66118 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xa668c0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xa9ea50 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xa9f310 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xaa40e8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xaa68f8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xaa73b0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xaa7188 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xab5718 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xac5cb8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xac65f8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xb3cf58 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb94270 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xb91670 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb92318 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xb95c50 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x14fc680 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x14f51e0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x14f7b70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x14fae80 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- UIFwkMasterProcess not running
- B4 NO_CLAIM (statusbar-frame-timeout): missing sidebar attach marker
- stock status bars not attached (LW/RW markers)
