# W5 full-OS boot 20261129-110948

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-7etsugj_`
- console: `evidence/statusline-b4-layout20-timegroup/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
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
- frames: 4 (16589300 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-b4-layout20-timegroup/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout20-timegroup/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout20-timegroup/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout20-timegroup/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout20-timegroup/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout20-timegroup/frame-1920x720-seq3-seq3.png`
- non-black frames: 3

## Crashes

- `node-startup-co` pid=1254 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1235 signal=6 pc=34f5863c lr=34f45c58
- `sh` pid=1227 signal=6 pc=3500c3fc lr=0003e9fc
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
src/cortex_elf.c: cannot read file
src/cortex_elf.c: cannot read file

Read : 0 MB   ==> 34.67%   
                                                                               
Compressed 61440 bytes into 21304 bytes ==> 34.67%
Time has been changed
NAC_FULLOS_PROC pattern=dbus-daemon pid=1219 comm=dbus-daemon
Time has been changed
NAC_FULLOS_MOCK unit=nac-mock-vehicle.service active=active
Time has been changed
[ 1588.050641] Exception: Crash in sem_dm_server` pid=8138 signal=6 pc=357d35dc lr=000c5cc0
- `sem_dm_server` pid=8138 signal=6 pc=357d35dc lr=000c5cc0

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xe51e68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe4eb40 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe9ddb8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe93b98 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xecbe80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xed8e20 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xecbd50 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xcd42b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xccb490 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xcd4138 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xef9cb0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf0a900 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xf65d80 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xf66688 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15efcc8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xf6dcc8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15f0e68 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x15f4600 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19283a0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1923140 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1925740 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19259d8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
