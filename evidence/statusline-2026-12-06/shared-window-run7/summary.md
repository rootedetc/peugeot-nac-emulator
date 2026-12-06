# W5 full-OS boot 20261206-231039

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 480s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-shared-window/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-kakuv8zf`
- console: `evidence/statusline-2026-12-06/shared-window-run7/console.log`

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
- frames: 7 (29031428 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/statusline-2026-12-06/shared-window-run7/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run7/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run7/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run7/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run7/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run7/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## Crashes

- `HMIInternalAppl` pid=2667 signal=11 pc=76f3a1dc lr=34f9fdb0

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x11d62c8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1260bf0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x131f730 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1323078 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1bf60a0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1bfb678 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1bfb070 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1bf9988 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1cbcc88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1352f28 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1cdabc8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1cdb188 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1cdc330 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1c20350 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1cdd700 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1cdded8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1cde3e8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1cdf130 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1cdff88 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1cdff60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1ce0f20 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1cda4d0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing visible clock or temperature group on the shared window
