# W5 full-OS boot 20261218-040358

- result: **PASS**
- stopped: `report-done+frame` after 328s
- image: `/Users/marko/orca/workspaces/peugeot/w90-carplay-s4/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-icsrmywl`
- console: `evidence/w90-carplay-s4-2026-12-18-slot4/repeat/boot/console.log`

## Required markers

- report done: True
- failed units: 1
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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `bluetooth.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 6 (24884952 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/w90-carplay-s4-2026-12-18-slot4/repeat/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w90-carplay-s4-2026-12-18-slot4/repeat/boot/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/w90-carplay-s4-2026-12-18-slot4/repeat/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w90-carplay-s4-2026-12-18-slot4/repeat/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w90-carplay-s4-2026-12-18-slot4/repeat/boot/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/w90-carplay-s4-2026-12-18-slot4/repeat/boot/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x17004a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1702c38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x175a3d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x175b1b0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1789338 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1788f00 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1799da0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x179b278 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x179ae38 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x179e888 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17a5340 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x17bc990 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x184bc38 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1832c50 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x21feb90 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x21f8700 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x21fccc0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x21fbc30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x216be88 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2205c20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x21d61b8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x221e490 error=0
- `com.ovip.afw.AudioService.AudioConnectInterface` object=0x2223c30 error=0
- `com.ovip.afw.AudioService.AudioContextProviderInterface` object=0x21d2df0 error=0
- `com.ovip.afw.AudioService.AudioContextProviderInterface` object=0x2225758 error=0
- `com.ovip.afw.AudioService.AudioContextProviderInterface` object=0x21d55b0 error=0
- `com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface` object=0x21c8cf0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
