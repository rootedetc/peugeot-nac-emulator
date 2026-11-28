# W5 full-OS boot 20261128-233531

- result: **PASS**
- stopped: `report-done+statusbar-frame` after 100s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-81h90ntu`
- console: `evidence/statusline-b4-layout16-rekick/console.log`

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
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `node-startup-controller.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 4 (16589180 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-b4-layout16-rekick/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-b4-layout16-rekick/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-b4-layout16-rekick/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-b4-layout16-rekick/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-b4-layout16-rekick/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-b4-layout16-rekick/frame-1920x720-seq3-seq3.png`
- non-black frames: 2

## Crashes

- `sem_cfg` pid=1259 signal=6 pc=35584f6c lr=34f4f8c0
- `node-startup-co` pid=1277 signal=11 pc=3552aac8 lr=3552a938

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x4800e8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x474220 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x501d90 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4fe8f0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x4f9298 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x505ec0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x5076c8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4cb610 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x50a128 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x507db0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x514bf8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x52b070 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x5fb828 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x54a8b0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x5f8ed8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x5fa7d0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x5f9d70 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x5f8dd0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x5fb168 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xcc36a0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xcc8a98 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xccf438 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
