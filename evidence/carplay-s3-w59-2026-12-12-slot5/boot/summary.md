# W5 full-OS boot 20261212-213712

- result: **PASS**
- stopped: `report-done+frame` after 114s
- image: `/private/tmp/nac-w59/carplay-s3/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-8as2n5s5`
- console: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-2026-12-12-slot5/boot/console.log`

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
- frames: 6 (24885956 bytes)
- first seq: 0, last seq: 5
- first PPM: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-2026-12-12-slot5/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-2026-12-12-slot5/boot/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-2026-12-12-slot5/boot/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `/private/tmp/nac-w59/carplay-s3/evidence/carplay-s3-w59-2026-12-12-slot5/boot/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1a624a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1a6cd50 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1ab2fa0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1abdd38 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1af6910 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1af9cb0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1afa140 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1afcb98 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b03838 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1b023b8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1b07868 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1b1e7f0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1b3f2c0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1bb5478 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x24993a0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1bd7540 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x24982d0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2495788 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x25608c8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x255ba78 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x255df20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x255f5e8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
