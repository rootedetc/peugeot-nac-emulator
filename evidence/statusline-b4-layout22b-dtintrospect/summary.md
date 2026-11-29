# W5 full-OS boot 20261129-175805

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-dwt1bhin`
- console: `evidence/statusline-b4-layout22b-dtintrospect/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 4
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `dlt.service` active=failed sub=failed
- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 4 (20272900 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-b4-layout22b-dtintrospect/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout22b-dtintrospect/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout22b-dtintrospect/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout22b-dtintrospect/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout22b-dtintrospect/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout22b-dtintrospect/frame-1920x720-seq3-seq3.png`
- non-black frames: 3

## Crashes

- `node-startup-co` pid=1290 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1275 signal=6 pc=35584f6c lr=34f4f8c0
- `sh` pid=1265 signal=6 pc=3500c3fc lr=0003e9fc
- `sem_dm_server` pid=8268 signal=6 pc=00092704 lr=000138b8

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1603550 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1605b68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1653bf8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x168df88 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x168b638 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x148c818 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1488220 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x148c498 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x148a0f8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x148a0e0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16b38b0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x16ca8d0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1752138 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1746d98 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1db0ca0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1db0080 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1db09e0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1db5890 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20e9c50 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x20e58c0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x20e55d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x20e7498 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- UIFwkMasterProcess not running
- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
