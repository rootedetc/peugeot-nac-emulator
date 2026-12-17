# W5 full-OS boot 20261218-003832

- result: **PASS**
- stopped: `report-done+frame` after 108s
- image: `/Users/marko/orca/workspaces/peugeot/w88-vibe-carplay-s3/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-2k8tzx8f`
- console: `/Users/marko/orca/workspaces/peugeot/w88-vibe-carplay-s3/evidence/w88-carplay-s3-2026-12-18-slot4/boot/console.log`

## Required markers

- report done: True
- failed units: 2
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
- `conn_recovery@bluetooth.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 6 (24885120 bytes)
- first seq: 0, last seq: 5
- first PPM: `/Users/marko/orca/workspaces/peugeot/w88-vibe-carplay-s3/evidence/w88-carplay-s3-2026-12-18-slot4/boot/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/orca/workspaces/peugeot/w88-vibe-carplay-s3/evidence/w88-carplay-s3-2026-12-18-slot4/boot/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `/Users/marko/orca/workspaces/peugeot/w88-vibe-carplay-s3/evidence/w88-carplay-s3-2026-12-18-slot4/boot/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/orca/workspaces/peugeot/w88-vibe-carplay-s3/evidence/w88-carplay-s3-2026-12-18-slot4/boot/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/orca/workspaces/peugeot/w88-vibe-carplay-s3/evidence/w88-carplay-s3-2026-12-18-slot4/boot/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `/Users/marko/orca/workspaces/peugeot/w88-vibe-carplay-s3/evidence/w88-carplay-s3-2026-12-18-slot4/boot/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x4f04a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x4f2c38 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x580248 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x57af38 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x5847a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x586588 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x588da8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x540d10 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x58fd80 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x58ef20 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x59c1a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x59b9b0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x64dfc0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x626da0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf27828 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x6673d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf22a48 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xf225b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xfee750 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xfea9d8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xfed4f8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xff31f0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
