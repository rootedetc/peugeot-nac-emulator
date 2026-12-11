# W5 full-OS boot 20261211-175228

- result: **PASS**
- stopped: `report-done+frame` after 94s
- image: `/private/tmp/nac-dec11-wave15/carplay-s1-run/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-r63vx7o7`
- console: `evidence/carplay-s1-2026-12-11-slot5/boot/console.log`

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
- frames: 6 (24885484 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/carplay-s1-2026-12-11-slot5/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/carplay-s1-2026-12-11-slot5/boot/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/carplay-s1-2026-12-11-slot5/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/carplay-s1-2026-12-11-slot5/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/carplay-s1-2026-12-11-slot5/boot/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/carplay-s1-2026-12-11-slot5/boot/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x22d5c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x227a60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2ad6f8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2a6da8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x2b15e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2b2e58 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2b57a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2b62e8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2b7080 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x2b75d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2c6f10 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2d7b38 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x34acd0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x3657c8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc521e0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xc4c9d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc4e1e8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xc50a50 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd19898 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xd10d28 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd16248 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd18328 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
