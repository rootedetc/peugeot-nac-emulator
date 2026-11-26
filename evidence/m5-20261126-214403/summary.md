# W5 full-OS boot 20261126-214403

- result: **PARTIAL**
- stopped: `report-done+frame` after 125s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-szrkn5j5`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261126-214403/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/False
- compose frames: 1
- crashes: 1
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 4 (16588880 bytes)
- first seq: 0, last seq: 3
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-214403/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-214403/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-214403/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-214403/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261126-214403/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261126-214403/frame-1920x720-seq3-seq3.png`
- non-black frames: 2

## Crashes

- `HMIInternalAppl` pid=2006 signal=11 pc=35e947bc lr=76f421dc

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x24d118 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x240958 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2cf228 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x298180 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x2d0540 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2d5470 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2d7788 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2da560 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2db518 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x2ddf90 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2e2820 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2f9cb8 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x31a520 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x3790a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc74a08 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x38e280 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xc6dd28 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xc72e48 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd3b840 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xd343a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xd39840 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xd3a380 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- stock status bars not attached (LW/RW markers)
