# W5 full-OS boot 20261206-195207

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-spec-status-frame/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-rwhcmhyz`
- console: `evidence/statusline-2026-12-06/spec-status-frame-run1/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 13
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
- frames: 6 (24883440 bytes)
- first seq: 0, last seq: 5
- first PPM: `evidence/statusline-2026-12-06/spec-status-frame-run1/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/spec-status-frame-run1/frame-last-1920x720-seq5.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/spec-status-frame-run1/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/spec-status-frame-run1/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/spec-status-frame-run1/frame-1920x720-seq5-seq5.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/spec-status-frame-run1/frame-1920x720-seq5-seq5.png`
- non-black frames: 4

## Crashes

- `HMIInternalAppl` pid=2649 signal=11 pc=76f5dc44 lr=34f9fdb0
- `AudioSystemAdap` pid=6396 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=6810 signal=6 pc=350eede4 lr=350eedd4
- `brsCore` pid=6242 signal=6 pc=350eddcc lr=350eddb0
- `AudioSystemAdap` pid=7688 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=8485 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=8910 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9271 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9624 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9987 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10340 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10709 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=11069 signal=6 pc=350eede4 lr=350eedd4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1b52c30 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1be4e48 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1cac320 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1c91e80 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x2580e98 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x257bfc8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x257e5d8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x257eda8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2640720 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): missing visible clock or temperature group on the shared window
