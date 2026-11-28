# W5 full-OS boot 20261128-231018

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-vwf04aa9`
- console: `evidence/statusline-b4-layout15-text/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/False
- compose frames: 1
- crashes: 4
- names: org.freedesktop.DBus=1[, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 2 (8294860 bytes)
- first seq: 0, last seq: 1
- first PPM: `evidence/statusline-b4-layout15-text/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout15-text/frame-last-1920x720-seq1.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout15-text/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout15-text/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout15-text/frame-1920x720-seq1-seq1.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout15-text/frame-1920x720-seq1-seq1.png`
- non-black frames: 1

## Crashes

- `sem_cfg` pid=1259 signal=6 pc=35584f6c lr=34f4f8c0
- `node-startup-co` pid=1278 signal=11 pc=3552aac8 lr=3552a938
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
Time has been changed
src/cortex_elf.c: cannot read file
src/cortex_elf.c: cannot read file
Time has been changed

Read : 0 MB   ==> 29.89%   
                                                                               
Compressed 61440 bytes into 18364 bytes ==> 29.89%

Read : 90 MB   ==> 4.98%   
                                                                               
Compressed 95125504 bytes into 4734850 bytes ==> 4.98%
Time has been changed
[ 1488.169101] Exception: Crash in sem_dm_server` pid=8282 signal=6 pc=350314d4 lr=350314c4
- `sem_dm_server` pid=8282 signal=6 pc=350314d4 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1b28d30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b2abd0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1bb9ac0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1b824a8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1bb0960 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1bb1f10 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1bbdb78 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1bc3780 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1bc1f88 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1bc6aa8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1bcbc70 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1bcee30 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1c73040 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1c67ba8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1cb1e30 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1cb2568 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x22e8dd0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1cb17d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2619710 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2614168 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2614520 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2616b90 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- D-Bus name not owned: org.freedesktop.DBus
- org.freedesktop.DBus not owned
- B4 NO_CLAIM (statusbar-frame-timeout): missing sidebar attach marker
- stock status bars not attached (LW/RW markers)
