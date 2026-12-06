# W5 full-OS boot 20261206-125649

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-d1/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-ujfx_2n7`
- console: `evidence/statusline-2026-12-06/orch-status-d1-run3/console.log`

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
- frames: 6 (24891184 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/statusline-2026-12-06/orch-status-d1-run3/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/orch-status-d1-run3/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/orch-status-d1-run3/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/orch-status-d1-run3/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/orch-status-d1-run3/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/orch-status-d1-run3/frame-1920x720-seq5-seq5.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1178 signal=6 pc=353dc184 lr=0000a210

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xbf14a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xbfca10 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc80550 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc4bd68 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc78e28 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc8e998 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xc8b028 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc80e38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc8d620 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xc8fac0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xc96f00 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xcad558 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xcce750 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xd1de78 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x16214b8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1627550 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x16227d8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x16249d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16efac0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x16e9558 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16e8fa8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x16f4410 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing visible clock or temperature group on the shared window
