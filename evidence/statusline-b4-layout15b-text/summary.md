# W5 full-OS boot 20261128-231430

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-3hbqujxl`
- console: `evidence/statusline-b4-layout15b-text/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 2 (8294860 bytes)
- first seq: 0, last seq: 1
- first PPM: `evidence/statusline-b4-layout15b-text/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout15b-text/frame-last-1920x720-seq1.ppm`
- non-black 1920x720 PPM: `None`
- non-black 1920x720 PNG: `None`
- last non-black 1920x720 PPM: `None`
- last non-black 1920x720 PNG: `None`
- non-black frames: 0

## Crashes

- `sem_cfg` pid=1262 signal=6 pc=353dc184 lr=0000a210
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
src/cortex_elf.c: cannot read file

                                                                               
Compressed 100728832 bytes into 3697867 bytes ==> 3.67%

Read : 0 MB   ==> 30.03%   
                                                                               
Compressed 61440 bytes into 18451 bytes ==> 30.03%
Time has been changed
Time has been changed
NAC_FULLOS_MOCK unit=nac-mock-net.service active=active
bluetooth.service: main process exited, code=exited, status=1/FAILURE
Unit bluetooth.service entered failed state.
Triggering OnFailure= dependencies of bluetooth.service.
Failed to enqueue OnFailure= job: Cannot assign requested address
Time has been changed
bluetooth.service holdoff time over, scheduling restart.
[ 1571.374355] Exception: Crash in sem_dm_server` pid=7922 signal=6 pc=000a2c10 lr=000927e4
- `sem_dm_server` pid=7922 signal=6 pc=000a2c10 lr=000927e4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1bc0158 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1bbb948 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c0a3d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c0a4d0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1c438f0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c45da8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1c48200 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c498e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c4dd38 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1c4f1e0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c5a3d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c6ad90 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1d3e098 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1d0aa70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1d35118 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1d36098 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1d37a78 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1d39418 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2406168 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2401190 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x24035c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2404748 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- NACF stream connected but no non-black 1920x720 frame (frames=2)
- B4 NO_CLAIM (statusbar-frame-timeout): missing sidebar attach marker
- stock status bars not attached (LW/RW markers)
