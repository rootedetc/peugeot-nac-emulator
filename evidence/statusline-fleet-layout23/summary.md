# W5 full-OS boot 20261129-195425

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 241s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-status/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-dj5il2jx`
- console: `evidence/statusline-fleet-layout23/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 4 (16589300 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-fleet-layout23/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-fleet-layout23/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-fleet-layout23/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-fleet-layout23/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-fleet-layout23/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-fleet-layout23/frame-1920x720-seq3-seq3.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1227 signal=6 pc=354206a8 lr=353c8ee0
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 

Read : 90 MB   ==> 4.97%   
                                                                               
Compressed 94617600 bytes into 4699464 bytes ==> 4.97%
src/cortex_elf.c: cannot read file
Time has been changed

Read : 0 MB   ==> 30.45%   
                                                                               
Compressed 61440 bytes into 18711 bytes ==> 30.45%
Time has been changed
Time has been changed
Time has been changed
[ 2002.490645] Exception: Crash in sem_dm_server` pid=7616 signal=6 pc=000ae790 lr=000ae790
- `sem_dm_server` pid=7616 signal=6 pc=000ae790 lr=000ae790

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x41d4f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x429b88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x4773b8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x479168 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x4b0cc8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x4b3658 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x4b33c0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4b4db0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x4b9978 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x4b6710 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4bf4d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4d7d40 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x575130 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x559e58 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x5a64b8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x5a7378 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x5a59a0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x5a80f0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf129b8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xf09e48 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf0f6c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf11450 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- D-Bus name not owned: org.ovip.uifwk
- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
