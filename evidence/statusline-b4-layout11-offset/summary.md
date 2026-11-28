# W5 full-OS boot 20261128-220907

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-xrqkzvef`
- console: `evidence/statusline-b4-layout11-offset/console.log`

## Required markers

- report done: True
- failed units: 3
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/False
- compose frames: 1
- crashes: 4
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `dlt.service` active=failed sub=failed
- `node-startup-controller.service` active=failed sub=failed
- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 2 (8294860 bytes)
- first seq: 0, last seq: 1
- first PPM: `evidence/statusline-b4-layout11-offset/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout11-offset/frame-last-1920x720-seq1.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout11-offset/frame-1920x720-seq1-seq1.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout11-offset/frame-1920x720-seq1-seq1.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout11-offset/frame-1920x720-seq1-seq1.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout11-offset/frame-1920x720-seq1-seq1.png`
- non-black frames: 1

## Crashes

- `node-startup-co` pid=1244 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1223 signal=6 pc=353dc184 lr=0000a210
- `sh` pid=1216 signal=6 pc=3500c3fc lr=0003e9fc
- `sem_dm_server` pid=8216 signal=6 pc=357d35dc lr=000c5cc0

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1809b20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1807118 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1856148 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1854668 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1881598 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x188fd70 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1891e98 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1893350 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x168a498 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1681038 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1687d70 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x18af0b0 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1949d30 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x19388b8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x195b460 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x195a280 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x195a9d0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x195cad0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x22e3130 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x22dc910 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x22e1920 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x22e4058 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing sidebar attach marker
- stock status bars not attached (LW/RW markers)
