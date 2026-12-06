# W5 full-OS boot 20261206-215314

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 360s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-shared-window/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-60yq_bd1`
- console: `evidence/statusline-2026-12-06/shared-window-run2/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 23
- startup order edges: 35/35 present (0 other-lane)
- startup order contract: present
- startup order missing: (none)
- systemd ordering cycles: 0
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 5 (20736252 bytes)
- first seq: 0, last seq: 4
- first PPM: `evidence/statusline-2026-12-06/shared-window-run2/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run2/frame-last-1920x720-seq4.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run2/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run2/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/shared-window-run2/frame-1920x720-seq4-seq4.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/shared-window-run2/frame-1920x720-seq4-seq4.png`
- non-black frames: 3

## Crashes

- `AudioSystemAdap` pid=6008 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=6538 signal=6 pc=350eede4 lr=350eedd4
- `brsCore` pid=5850 signal=6 pc=350eddcc lr=350eddb0
- `AudioSystemAdap` pid=7440 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=8234 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=8642 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9001 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9364 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9727 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10092 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10457 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10815 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=11181 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=11550 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=11920 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=12290 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=12656 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=13018 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=13388 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=13750 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=14118 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=14486 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=15048 signal=6 pc=350eede4 lr=350eedd4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x8323c8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x8c7a58 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x907fc0 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x96cb20 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1261018 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x97e170 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x125e290 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x1260220 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1320b88 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1322010 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1325580 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1289198 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1344b00 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1286390 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1346230 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1346138 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x13469a0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x13472e0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1347e38 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1348178 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1348f68 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x13495b0 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing visible clock or temperature group on the shared window
