# W5 full-OS boot 20261218-004631

- result: **PASS**
- stopped: `report-done+frame` after 298s
- image: `/Users/marko/orca/workspaces/peugeot/w89-carplay-s3-useron/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/oacp-501/04b9e083/run-VLvwJ7/nac-fullos-zejxend8`
- console: `/Users/marko/orca/workspaces/peugeot/w89-carplay-s3-useron/evidence/w89-carplay-s3-useron-baseline-slot4/boot/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 6 (24884984 bytes)
- first seq: 0, last seq: 5
- first PPM: `/Users/marko/orca/workspaces/peugeot/w89-carplay-s3-useron/evidence/w89-carplay-s3-useron-baseline-slot4/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/orca/workspaces/peugeot/w89-carplay-s3-useron/evidence/w89-carplay-s3-useron-baseline-slot4/boot/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `/Users/marko/orca/workspaces/peugeot/w89-carplay-s3-useron/evidence/w89-carplay-s3-useron-baseline-slot4/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/orca/workspaces/peugeot/w89-carplay-s3-useron/evidence/w89-carplay-s3-useron-baseline-slot4/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/orca/workspaces/peugeot/w89-carplay-s3-useron/evidence/w89-carplay-s3-useron-baseline-slot4/boot/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `/Users/marko/orca/workspaces/peugeot/w89-carplay-s3-useron/evidence/w89-carplay-s3-useron-baseline-slot4/boot/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xf4d3c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf56b88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xfa6148 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xfa48a0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xfd3458 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xfe7128 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xfe3908 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xfe3cd0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xfe86b0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xfe5cf0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xff5e40 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x10066e8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x10273c8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x10a6e88 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a40b30 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1a3a078 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1a3ebb0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a3d478 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a1f028 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1013a18 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a12788 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1a11140 error=0
- `com.ovip.afw.AudioService.AudioConnectInterface` object=0x1a194e0 error=0
- `com.ovip.afw.AudioService.AudioContextProviderInterface` object=0x1a18ec8 error=0
- `com.ovip.afw.AudioService.AudioContextProviderInterface` object=0x19a9ea8 error=0
- `com.ovip.afw.AudioService.AudioContextProviderInterface` object=0x19aa468 error=0
- `com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface` object=0x1a64f00 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
