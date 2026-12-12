# W5 full-OS boot 20261212-184052

- result: **PASS**
- stopped: `report-done+frame` after 125s
- image: `/private/tmp/nac-dec12-wave46-carplay-slot5/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-5zg1cavn`
- console: `/private/tmp/nac-dec12-wave46-carplay-slot5/evidence/carplay-s3-dipo-2026-12-12-slot5/boot/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `bluetooth.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 7 (29033104 bytes)
- first seq: 0, last seq: 6
- first PPM: `/private/tmp/nac-dec12-wave46-carplay-slot5/evidence/carplay-s3-dipo-2026-12-12-slot5/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `/private/tmp/nac-dec12-wave46-carplay-slot5/evidence/carplay-s3-dipo-2026-12-12-slot5/boot/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `/private/tmp/nac-dec12-wave46-carplay-slot5/evidence/carplay-s3-dipo-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/private/tmp/nac-dec12-wave46-carplay-slot5/evidence/carplay-s3-dipo-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/private/tmp/nac-dec12-wave46-carplay-slot5/evidence/carplay-s3-dipo-2026-12-12-slot5/boot/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `/private/tmp/nac-dec12-wave46-carplay-slot5/evidence/carplay-s3-dipo-2026-12-12-slot5/boot/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x136b5c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1365a60 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x13eaa28 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x13b4a08 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x13ecc38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x13ef508 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x13f64c8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x13f4948 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x13f7c20 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x13f5e90 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x14057c0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x14106b8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x149bb58 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1490088 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1d905d8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1d8b2c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1d8d3a8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1d8aeb0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e57728 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1e575b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e55fc8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e553e0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
