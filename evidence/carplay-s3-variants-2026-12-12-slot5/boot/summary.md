# W5 full-OS boot 20261212-200502

- result: **PASS**
- stopped: `report-done+frame` after 109s
- image: `/Users/marko/.zeron/worktrees/peugeot/swift-maple/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-5xhj7wtc`
- console: `/Users/marko/.zeron/worktrees/peugeot/swift-maple/evidence/carplay-s3-variants-2026-12-12-slot5/boot/console.log`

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
- frames: 5 (20738688 bytes)
- first seq: 0, last seq: 4
- first PPM: `/Users/marko/.zeron/worktrees/peugeot/swift-maple/evidence/carplay-s3-variants-2026-12-12-slot5/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/.zeron/worktrees/peugeot/swift-maple/evidence/carplay-s3-variants-2026-12-12-slot5/boot/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `/Users/marko/.zeron/worktrees/peugeot/swift-maple/evidence/carplay-s3-variants-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/.zeron/worktrees/peugeot/swift-maple/evidence/carplay-s3-variants-2026-12-12-slot5/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/.zeron/worktrees/peugeot/swift-maple/evidence/carplay-s3-variants-2026-12-12-slot5/boot/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `/Users/marko/.zeron/worktrees/peugeot/swift-maple/evidence/carplay-s3-variants-2026-12-12-slot5/boot/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x15ea4a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x15ee300 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1644f98 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1646098 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1673318 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x167cfe0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1684290 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16855c8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x168b820 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1690580 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x168f048 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16a6e48 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x16c7670 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1728060 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x201c1a0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x201b230 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x201bc80 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x201f0a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20e88a0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x20e1a68 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20e56a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20e3b48 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
