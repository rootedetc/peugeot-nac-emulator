# W5 full-OS boot 20261206-220936

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 360s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-shared-window/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-cca0gmx0`
- console: `evidence/statusline-2026-12-06/shared-window-run3/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: False/False
- compose frames: 1
- crashes: 0
- startup order edges: 35/35 present (0 other-lane)
- startup order contract: present
- startup order missing: (none)
- systemd ordering cycles: 0
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 4 (16600632 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-2026-12-06/shared-window-run3/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run3/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run3/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run3/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run3/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run3/frame-1920x720-seq3-seq3.png`
- non-black frames: 3

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1653868 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x16e4c20 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1700e18 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x17a6f68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x207b988 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x207b7d8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x207f9f0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x207f968 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17b5740 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x21186a0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1714e70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20849b8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x211c560 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x21148d0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x17b4728 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17b3e20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x211ef40 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x17bf030 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x21230a8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x213cda0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x213b540 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2141380 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing shared-layout marker
- stock status bars not attached (LW/RW markers)
