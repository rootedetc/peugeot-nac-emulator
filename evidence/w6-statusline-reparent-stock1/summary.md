# W5 full-OS boot 20261126-220750

- result: **PASS**
- stopped: `report-done+frame` after 124s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-j6d0hxs2`
- console: `evidence/w6-statusline-reparent-stock1/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 0
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 7 (29030540 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/w6-statusline-reparent-stock1/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-statusline-reparent-stock1/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/w6-statusline-reparent-stock1/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-statusline-reparent-stock1/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-statusline-reparent-stock1/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/w6-statusline-reparent-stock1/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1e02118 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1df6250 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e81888 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e82cb0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1e87600 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e8f638 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1e79b08 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e8b3a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e91ac8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1e914a8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1e974b8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1eadf58 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1f2a958 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1e9afd8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2822ce8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2822c50 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2823fe0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2822680 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x28f0920 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x28e9ae8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x28eebb8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x28ef498 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
