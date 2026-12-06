# W5 full-OS boot 20261206-184957

- result: **PARTIAL**
- stopped: `report-done` after 269s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-spec-startup-b/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-3om41cm6`
- console: `evidence/startup-2026-12-06/smp4-quiet-stock-run1/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: False/False
- compose frames: 1
- crashes: 2
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 1 (4148636 bytes)
- first seq: 0, last seq: 0
- first PPM: `evidence/startup-2026-12-06/smp4-quiet-stock-run1/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/startup-2026-12-06/smp4-quiet-stock-run1/frame-last-1920x720-seq0.ppm`
- non-black 1920x720 PPM: `None`
- non-black 1920x720 PNG: `None`
- last non-black 1920x720 PPM: `None`
- last non-black 1920x720 PNG: `None`
- non-black frames: 0

## Crashes

- `sem_cfg` pid=1266 signal=6 pc=34f5863c lr=34f45c58
- `sem_dm_server` pid=7655 signal=6 pc=357d2ff4 lr=357d2be4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1011550 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x101db88 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x109fc00 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x109c200 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1099538 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x10a7478 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x10a6620 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x10aa728 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x10abdd0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x10aea08 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x10bbb28 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x10cbda8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1169e50 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x114a7e0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x119a508 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1160ee8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x119c118 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x119b110 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- NACF stream connected but no non-black 1920x720 frame (frames=1)
- stock status bars not attached (LW/RW markers)
