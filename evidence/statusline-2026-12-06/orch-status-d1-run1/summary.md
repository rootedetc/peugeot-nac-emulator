# W5 full-OS boot 20261206-123920

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 241s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-d1/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-lh8t7k01`
- console: `evidence/statusline-2026-12-06/orch-status-d1-run1/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 1
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 7 (29038084 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/statusline-2026-12-06/orch-status-d1-run1/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/orch-status-d1-run1/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/orch-status-d1-run1/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/orch-status-d1-run1/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/orch-status-d1-run1/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/orch-status-d1-run1/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1179 signal=6 pc=3540fbbc lr=353ded9c

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1267550 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x126b2b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x12b75f0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x12b8078 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x12ee478 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x12fe140 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x13009a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1303d58 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1303208 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x130ccf0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1312b00 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x13237e8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x139d3b0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1399e80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c992d8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1c9f060 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c98fc0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1ca3708 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1d658c0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1d5e698 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1d64168 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1d6a268 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing shared-layout marker
