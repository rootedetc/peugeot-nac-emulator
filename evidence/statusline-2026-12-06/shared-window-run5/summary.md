# W5 full-OS boot 20261206-224959

- result: **PASS**
- stopped: `report-done+statusbar-frame` after 110s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-shared-window/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-5ztpkdlu`
- console: `evidence/statusline-2026-12-06/shared-window-run5/console.log`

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
- frames: 8 (33179696 bytes)
- first seq: 0, last seq: 7
- first PPM: `evidence/statusline-2026-12-06/shared-window-run5/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run5/frame-last-1920x720-seq7.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run5/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run5/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run5/frame-1920x720-seq7-seq7.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run5/frame-1920x720-seq7-seq7.png`
- non-black frames: 6

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x11123c8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1197508 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x129b370 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1250af0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b3bf00 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1b3c8b0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b3d0e8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1b3d4a0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1c02df0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c2ff08 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c2efa8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c18048 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c2d400 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c2ea30 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1c18578 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c2cc30 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c2d070 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1c18898 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1c2e2a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1bf5fe8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1bf6e58 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1bf70e0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
