# W5 full-OS boot 20261206-222655

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 480s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-shared-window/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-jp80lrxj`
- console: `evidence/statusline-2026-12-06/shared-window-run4/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 36
- startup order edges: 35/35 present (0 other-lane)
- startup order contract: present
- startup order missing: (none)
- systemd ordering cycles: 0
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 5 (20736324 bytes)
- first seq: 0, last seq: 4
- first PPM: `evidence/statusline-2026-12-06/shared-window-run4/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run4/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run4/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run4/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run4/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run4/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `HMIInternalAppl` pid=2641 signal=11 pc=76ebd164 lr=34f9fdb0
- `AudioSystemAdap` pid=6105 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=6632 signal=6 pc=350eede4 lr=350eedd4
- `brsCore` pid=5981 signal=6 pc=350eddcc lr=350eddb0
- `AudioSystemAdap` pid=7503 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=8301 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=8717 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9071 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9425 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9779 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10144 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10499 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10857 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=11217 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=11573 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=11931 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=12291 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=12656 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=13016 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=13376 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=13727 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=14090 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=14448 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=14810 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=15175 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=15533 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=15892 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=16250 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=16610 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=16966 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=17324 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=17682 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=18041 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=18401 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=18759 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=19115 signal=6 pc=350eede4 lr=350eedd4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x177a450 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x180c670 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x18ba7a8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x18ce340 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x21a3ba0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x18bf660 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x21a5d08 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x21a8500 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2268920 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x226bfa0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x226d1b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x228bd68 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x228c580 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x228c7f0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x228e058 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x228df60 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x228e7c8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x228bee8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x228fec8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x22903a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2290db0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x2290fd0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing visible clock or temperature group on the shared window
