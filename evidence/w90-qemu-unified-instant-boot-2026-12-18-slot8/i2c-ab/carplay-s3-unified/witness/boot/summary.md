# W5 full-OS boot 20261218-043941

- result: **PASS**
- stopped: `report-done+frame` after 268s
- image: `/Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-d88bwgno`
- console: `/Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/i2c-ab/carplay-s3-unified/witness/boot/console.log`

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
- frames: 5 (20737836 bytes)
- first seq: 0, last seq: 4
- first PPM: `/Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/i2c-ab/carplay-s3-unified/witness/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/i2c-ab/carplay-s3-unified/witness/boot/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `/Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/i2c-ab/carplay-s3-unified/witness/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/i2c-ab/carplay-s3-unified/witness/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/i2c-ab/carplay-s3-unified/witness/boot/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `/Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/i2c-ab/carplay-s3-unified/witness/boot/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xeee550 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xef1a30 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf3f420 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf49200 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xf83738 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf83f98 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xf84108 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf89d38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf8c618 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xf8d0b8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf9a438 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xfa9e28 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x103ff60 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x101c940 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19e33e0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x19dc790 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19df530 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19deb28 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19b5260 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x19fdde0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19fe1b0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xfb5140 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
