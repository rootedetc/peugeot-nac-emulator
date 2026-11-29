# W5 full-OS boot 20261129-102934

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 241s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-fcy_cbpz`
- console: `evidence/statusline-b4-layout17-carinfo/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 3
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 4 (16815604 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-b4-layout17-carinfo/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout17-carinfo/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout17-carinfo/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout17-carinfo/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout17-carinfo/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout17-carinfo/frame-1920x720-seq3-seq3.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1264 signal=6 pc=34f5863c lr=34f45c58
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
src/cortex_elf.c: cannot read file
src/cortex_elf.c: cannot read file
Time has been changed

Read : 0 MB   ==> 30.04%   
                                                                               
Compressed 61440 bytes into 18459 bytes ==> 30.04%
Time has been changed
Time has been changed
Time has been changed
[ 1557.310701] Exception: Crash in sem_dm_server` pid=7926 signal=6 pc=350eee94 lr=350eee84
- `sem_dm_server` pid=7926 signal=6 pc=350eee94 lr=350eee84

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xaf5cf0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb00b40 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb511a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb84b70 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xb89c70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb91098 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xb8cbc8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb90930 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xb8d178 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xb91b40 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xb9ff80 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xbafee0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xbcfef8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xc3d9d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc7cd38 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xc80580 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc7e350 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x12b2720 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x15ea5d8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x15e6628 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x15e9150 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15e8190 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
