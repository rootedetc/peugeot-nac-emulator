# W5 full-OS boot 20261128-221349

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-64p1fyuz`
- console: `evidence/statusline-b4-layout12-restore/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 3 (12442080 bytes)
- first seq: 0, last seq: 2
- first PPM: `evidence/statusline-b4-layout12-restore/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout12-restore/frame-last-1920x720-seq2.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout12-restore/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout12-restore/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout12-restore/frame-1920x720-seq2-seq2.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout12-restore/frame-1920x720-seq2-seq2.png`
- non-black frames: 2

## Crashes

- `sem_cfg` pid=1241 signal=6 pc=35039494 lr=35039a8c
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
Time has been changed
NAC_FULLOS_MOCK_FINAL unit=nac-mock-vehicle.service active=active
src/cortex_elf.c: cannot read file

Read : 0 MB   ==> 30.03%   
                                                                               
Time has been changed
Compressed 61440 bytes into 18453 bytes ==> 30.03%
Time has been changed
NAC_FULLOS_MOCK_FINAL unit=nac-mock-radio.service active=active
[ 1499.448281] Exception: Crash in sem_dm_server` pid=7838 signal=6 pc=00092704 lr=000138b8
- `sem_dm_server` pid=7838 signal=6 pc=00092704 lr=000138b8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x6a0088 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x6a27b0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x730f40 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x6fadf0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x726060 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x731ba0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x729080 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x6f94a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x73ed40 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x7435e0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x749368 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x759d48 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x779d70 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x7dcf60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x829020 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x8264a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x82a590 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xe5d540 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1190200 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x118f7b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x118d660 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x118f530 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
