# W5 full-OS boot 20261211-191749

- result: **PASS**
- stopped: `report-done+frame` after 107s
- image: `/private/tmp/nac-dec11-wave21/carplay-s2-live/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-bxnw2bjr`
- console: `evidence/carplay-s2-unit-2026-12-11-slot5/boot/console.log`

## Required markers

- report done: True
- failed units: 1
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

- `bluetooth.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 7 (29032728 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/carplay-s2-unit-2026-12-11-slot5/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/carplay-s2-unit-2026-12-11-slot5/boot/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/carplay-s2-unit-2026-12-11-slot5/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/carplay-s2-unit-2026-12-11-slot5/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/carplay-s2-unit-2026-12-11-slot5/boot/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/carplay-s2-unit-2026-12-11-slot5/boot/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1207 signal=6 pc=350eba30 lr=350eb9f8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xa025c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x9fca60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xa4b038 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xa7a8b8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xa858d8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xa8d9d0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xa8a620 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xa892e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xa91a20 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xa8e920 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xa9c5b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xaacb20 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0xb4b030 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0xb3a7e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x14272e8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x14223d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1421770 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1421d00 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x14ee960 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x14e5df0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x14ecec0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x14eb9b0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
