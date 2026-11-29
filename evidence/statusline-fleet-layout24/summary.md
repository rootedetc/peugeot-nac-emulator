# W5 full-OS boot 20261129-203025

- result: **PASS**
- stopped: `report-done+statusbar-frame` after 130s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-status/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-7yn3pypm`
- console: `evidence/statusline-fleet-layout24/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 3
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1[
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 4 (16589240 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-fleet-layout24/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-fleet-layout24/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-fleet-layout24/frame-1920x720-seq3-seq3.ppm`
- non-black 1920x720 PNG: `evidence/statusline-fleet-layout24/frame-1920x720-seq3-seq3.png`
- last non-black 1920x720 PPM: `evidence/statusline-fleet-layout24/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-fleet-layout24/frame-1920x720-seq3-seq3.png`
- non-black frames: 1

## Crashes

- `node-startup-co` pid=1268 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1248 signal=6 pc=34f5863c lr=34f45c58
- `sem_dm_server` pid=8026 signal=6 pc=357d35dc lr=000c5cc0

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x20ec5c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f73538 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2166c18 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2135548 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x2163288 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2175f68 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2175d10 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2134fd0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x21741e0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x21788c8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2184c40 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2194cb0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x21b4c28 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x22342c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2893be0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2892670 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2896550 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x2897078 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x292eaa8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x292f600 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x29316b0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x29320f0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)
