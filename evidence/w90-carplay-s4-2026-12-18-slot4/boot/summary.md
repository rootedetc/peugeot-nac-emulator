# W5 full-OS boot 20261218-035818

- result: **PARTIAL**
- stopped: `report-done` after 330s
- image: `/Users/marko/orca/workspaces/peugeot/w90-carplay-s4/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-5j98xz00`
- console: `evidence/w90-carplay-s4-2026-12-18-slot4/boot/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 0
- startup order edges: 35/35 present (0 other-lane)
- startup order contract: present
- startup order missing: (none)
- systemd ordering cycles: 0
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `bluetooth.service` active=failed sub=failed
- `conn_recovery@bluetooth.service` active=failed sub=failed

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x131c028 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x130ec80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x135c7c0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x13979f8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1394e58 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x13948c8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1394f70 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x13a93b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x13a7fe8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x13ac558 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x13b8190 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x13c8978 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1464048 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1458ad0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e02958 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1dfc418 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e001d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1dff000 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e00f60 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1dcab00 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1dd5828 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1dd1d30 error=0
- `com.ovip.afw.AudioService.AudioConnectInterface` object=0x1ddb360 error=0
- `com.ovip.afw.AudioService.AudioContextProviderInterface` object=0x1d6abf0 error=0
- `com.ovip.afw.AudioService.AudioContextProviderInterface` object=0x1ddb2b8 error=0
- `com.ovip.afw.AudioService.AudioContextProviderInterface` object=0x1d6bc68 error=0
- `com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface` object=0x1e2aaf0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed

## Problems

- NAC_RT_STREAM_CONNECTED missing from the console
