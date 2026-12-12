# W5 full-OS boot 20261212-180924

- result: **PASS**
- stopped: `report-done+frame` after 112s
- image: `/private/tmp/nac-dec12-wave42/carplay-s3/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-9xqojlv4`
- console: `/private/tmp/nac-dec12-wave42/carplay-s3/evidence/carplay-s3-2026-12-12-slot5/boot/console.log`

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
- frames: 7 (29033144 bytes)
- first seq: 0, last seq: 6
- first PPM: `/private/tmp/nac-dec12-wave42/carplay-s3/evidence/carplay-s3-2026-12-12-slot5/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `/private/tmp/nac-dec12-wave42/carplay-s3/evidence/carplay-s3-2026-12-12-slot5/boot/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `/private/tmp/nac-dec12-wave42/carplay-s3/evidence/carplay-s3-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/private/tmp/nac-dec12-wave42/carplay-s3/evidence/carplay-s3-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/private/tmp/nac-dec12-wave42/carplay-s3/evidence/carplay-s3-2026-12-12-slot5/boot/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `/private/tmp/nac-dec12-wave42/carplay-s3/evidence/carplay-s3-2026-12-12-slot5/boot/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x20a34a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20a5c70 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2132be8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x212dc50 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x212bee0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x212a050 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x213c5d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2139590 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x213f688 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x21490b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x21482f8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x215f6b8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x21d9d30 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x21ef7b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2ad4530 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2ad44f8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2ad4ed8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2ad9af8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2ba1898 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2b9a3f8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2b9cef0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2b9ec78 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
