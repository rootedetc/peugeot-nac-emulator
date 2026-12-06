# W5 full-OS boot 20261206-233654

- result: **PASS**
- stopped: `report-done+statusbar-frame` after 119s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-window-b/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-1o8fx03u`
- console: `evidence/statusline-2026-12-06/window-b-run1/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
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
- frames: 7 (29032412 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/statusline-2026-12-06/window-b-run1/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/window-b-run1/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/window-b-run1/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/window-b-run1/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/window-b-run1/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/window-b-run1/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x7c5780 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x859028 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x91ad98 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x9030b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x933990 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x11ef638 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x11f16d8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x11f2360 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x12b29c8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x12b7248 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x12b7540 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x92fce8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x12dfe50 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x12e5800 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x12e6498 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x12e6c20 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x12e6f48 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x12e8120 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x12e8330 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x12e8c38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x12d41c0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x12e9e50 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
