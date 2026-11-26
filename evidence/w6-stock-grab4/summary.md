# W5 full-OS boot 20261126-004703

- result: **PASS**
- stopped: `report-done+frame` after 145s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-fs07m5ef`
- console: `evidence/w6-stock-grab4/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 2
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 8 (33177760 bytes)
- first seq: 0, last seq: 7
- first PPM: `evidence/w6-stock-grab4/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-grab4/frame-last-1920x720-seq7.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-grab4/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-grab4/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-grab4/frame-1920x720-seq7-seq7.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-grab4/frame-1920x720-seq7-seq7.png`
- non-black frames: 6

## Crashes

- `sem_cfg` pid=1030 signal=6 pc=350eba30 lr=350eb9f8
- `HMIInternalAppl` pid=2417 signal=11 pc=36639cfc lr=36ec8700

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xedfb20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xedb718 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf5a428 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf2b138 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xf58860 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf6d620 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xf67948 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf6d138 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xf6e220 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xf704b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf75018 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xf8c648 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x10294e0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x101a128 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19003e8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1900b80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1904a28 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1902e88 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19ce788 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x19c7950 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x19cc968 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x19cb780 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)
