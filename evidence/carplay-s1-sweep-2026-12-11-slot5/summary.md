# W5 full-OS boot 20261211-183249

- result: **PASS**
- stopped: `report-done+frame` after 98s
- image: `/private/tmp/nac-dec11-wave19/carplay-sweep-live/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-76yvk3x0`
- console: `evidence/carplay-s1-sweep-2026-12-11-slot5/boot/console.log`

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
- frames: 7 (29032648 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/carplay-s1-sweep-2026-12-11-slot5/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/carplay-s1-sweep-2026-12-11-slot5/boot/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/carplay-s1-sweep-2026-12-11-slot5/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/carplay-s1-sweep-2026-12-11-slot5/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/carplay-s1-sweep-2026-12-11-slot5/boot/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/carplay-s1-sweep-2026-12-11-slot5/boot/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1ede4a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1ee0c38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f6cee8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f68680 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1f65b60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f7b688 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1f670d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f76988 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f7bfe8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1f79e18 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f81a98 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f99cc0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x202fc18 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x200e678 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x290f8c8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2911b20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2912058 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x290f9b8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x29dc7c0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x29d6258 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2918b80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x29daed0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
