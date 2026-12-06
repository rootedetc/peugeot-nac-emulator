# W5 full-OS boot 20261201-211604

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/f3-status-b3/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-b3-l27c`
- console: `evidence/statusline-2026-12-01/f3-b3-layout27-pushcheck-run3/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 0 (420 bytes)
- first seq: None, last seq: None
- first PPM: `None`
- last 1920x720 PPM: `None`
- non-black 1920x720 PPM: `None`
- non-black 1920x720 PNG: `None`
- last non-black 1920x720 PPM: `None`
- last non-black 1920x720 PNG: `None`
- non-black frames: 0

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xea74a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xea9c70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf01c58 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf02590 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xf3c7d8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf3e620 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xf40a88 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf3ff48 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf45ca8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xf40510 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf52ea8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf636a0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xff8eb0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xfd7480 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x101bc68 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x101cff8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x18d8d80 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x18de2a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19a57f0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x199e350 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19a3a70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19a5e98 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- NACF stream connected but no non-black 1920x720 frame (frames=0)
- B4 NO_CLAIM (statusbar-frame-timeout): missing shared-layout marker
