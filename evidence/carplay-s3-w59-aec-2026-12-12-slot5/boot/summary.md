# W5 full-OS boot 20261212-215426

- result: **PASS**
- stopped: `report-done+frame` after 130s
- image: `/private/tmp/nac-w59/carplay-s3/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-iytx7vdy`
- console: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-aec-2026-12-12-slot5/boot/console.log`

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
- frames: 6 (24886056 bytes)
- first seq: 0, last seq: 5
- first PPM: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-aec-2026-12-12-slot5/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-aec-2026-12-12-slot5/boot/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-aec-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-aec-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-aec-2026-12-12-slot5/boot/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-aec-2026-12-12-slot5/boot/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x104e528 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1050c80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x10dead0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x10d86c8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x10e4d00 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x10e7908 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x10e8a20 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x10e6618 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x10eaca0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x10ea858 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x10fa9a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x110a788 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1184508 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x112b650 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a7f910 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1a859a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a83618 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1a82590 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1b4cc38 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1b488a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1b497d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b4a1f8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
