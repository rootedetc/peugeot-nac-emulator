# W5 full-OS boot 20261129-175306

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-3591gwrc`
- console: `evidence/statusline-b4-layout22-dtintrospect/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: False/False
- compose frames: 1
- crashes: 4
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `dlt.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 2 (8294860 bytes)
- first seq: 0, last seq: 1
- first PPM: `evidence/statusline-b4-layout22-dtintrospect/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout22-dtintrospect/frame-last-1920x720-seq1.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout22-dtintrospect/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout22-dtintrospect/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout22-dtintrospect/frame-1920x720-seq1-seq1.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout22-dtintrospect/frame-1920x720-seq1-seq1.png`
- non-black frames: 1

## Crashes

- `sem_cfg` pid=1218 signal=6 pc=34f58c84 lr=34f48db4
- `sh` pid=1208 signal=6 pc=3500c3fc lr=0003e9fc
- `, thread , signal , , 
Exception: Crash in , thread , signal , , 
src/cortex_elf.c: cannot read file
Time has been changed

Read : 0 MB   ==> 32.13%   
                                                                               
Compressed 61440 bytes into 19742 bytes ==> 32.13%
NAC_FULLOS_MOCK_READY unit=nac-mock-nav.service marker=NAC_MOCK_NAV_HOOK line=-
Time has been changed
[ 1694.246049] Exception: Crash in sem_dm_server` pid=8011 signal=6 pc=000a2c10 lr=000927e4
- `sem_dm_server` pid=8011 signal=6 pc=000a2c10 lr=000927e4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x16fe550 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1700cb0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x174f3e8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x174f040 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1794100 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1792038 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x17936a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x158dec8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15872d8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x158c160 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17b4f60 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17bf478 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x18414c0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x18280d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1eacd60 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x184e980 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1eb02e8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1eae4e0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x21e49d0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x21ddf18 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing shared-layout marker
- stock status bars not attached (LW/RW markers)
