# W5 full-OS boot 20261206-124415

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-d1/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-6qpcy36m`
- console: `evidence/statusline-2026-12-06/orch-status-d1-run2/console.log`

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
- frames: 5 (20744004 bytes)
- first seq: 0, last seq: 4
- first PPM: `evidence/statusline-2026-12-06/orch-status-d1-run2/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/orch-status-d1-run2/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/orch-status-d1-run2/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/orch-status-d1-run2/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/orch-status-d1-run2/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/orch-status-d1-run2/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `sem_cfg` pid=1179 signal=6 pc=350eba30 lr=350eb9f8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xcab5c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xca5a60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd28460 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xcf4cd8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xd2cc68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd30bc8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xd2f540 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd35e48 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd38c70 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xd394d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd44ee8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd55840 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xdf1a98 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xdef4b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x16cb388 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x16c9560 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x16cbc48 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x16cfce0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1797a68 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1790fb0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17944a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1794ca8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing visible clock or temperature group on the shared window
