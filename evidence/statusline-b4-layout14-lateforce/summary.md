# W5 full-OS boot 20261128-222930

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-3sifmvz2`
- console: `evidence/statusline-b4-layout14-lateforce/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 4
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 2 (8294860 bytes)
- first seq: 0, last seq: 1
- first PPM: `evidence/statusline-b4-layout14-lateforce/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout14-lateforce/frame-last-1920x720-seq1.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout14-lateforce/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout14-lateforce/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout14-lateforce/frame-1920x720-seq1-seq1.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout14-lateforce/frame-1920x720-seq1-seq1.png`
- non-black frames: 1

## Crashes

- `node-startup-co` pid=1258 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1233 signal=6 pc=354206a8 lr=353c8ee0
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 

Read : 0 MB   ==> 37.72%   
                                                                               
Compressed 61440 bytes into 23178 bytes ==> 37.72%
Time has been changed
Time has been changed
Time has been changed
[ 1513.089227] Exception: Crash in sem_dm_server` pid=8275 signal=6 pc=000c9c68 lr=34f89610
- `sem_dm_server` pid=8275 signal=6 pc=000c9c68 lr=34f89610

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1757e68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1754948 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x17d77d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17a3d78 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x17dcef8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x17dedd0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x17dc000 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17e0cd0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x17e55a0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x17ed8f8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17f3cf0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x18048a8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1894180 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1898368 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f021c0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1f03e98 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f05250 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1f052c0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x223a588 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2233ad0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x22370a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2235ed0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
