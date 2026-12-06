# W5 full-OS boot 20261206-160929

- result: **PARTIAL**
- stopped: `statusbar-frame-timeout` after 241s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/orch-status-fidelity-terra/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-hkyc6g20`
- console: `evidence/statusline-2026-12-06/terra-dt-disp-run1/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 14
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 4 (16589032 bytes)
- first seq: 0, last seq: 3
- first PPM: `evidence/statusline-2026-12-06/terra-dt-disp-run1/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/statusline-2026-12-06/terra-dt-disp-run1/frame-last-1920x720-seq3.ppm`
- non-black 1920x720 PPM: `evidence/statusline-2026-12-06/terra-dt-disp-run1/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/statusline-2026-12-06/terra-dt-disp-run1/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/statusline-2026-12-06/terra-dt-disp-run1/frame-1920x720-seq3-seq3.ppm`
- last non-black 1920x720 PNG: `evidence/statusline-2026-12-06/terra-dt-disp-run1/frame-1920x720-seq3-seq3.png`
- non-black frames: 2

## Crashes

- `HMIInternalAppl` pid=2813 signal=11 pc=76e8c8fc lr=34f9fdb0
- `AudioManager` pid=6078 signal=6 pc=34f59910 lr=34f46de0
- `AudioSystemAdap` pid=6423 signal=6 pc=350eede4 lr=350eedd4
- `brsCore` pid=6076 signal=6 pc=350eddcc lr=350eddb0
- `AudioSystemAdap` pid=7332 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=7937 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=8603 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=8976 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9357 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=9726 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10103 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10486 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=10857 signal=6 pc=350eede4 lr=350eedd4
- `AudioSystemAdap` pid=11234 signal=6 pc=350eede4 lr=350eedd4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x3fc590 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x48dc28 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x4d1d40 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x54c960 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe25448 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xe254f8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe27b40 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0xe27540 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe531f8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe4fb38 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xe53820 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x4c5600 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x4b01d8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x5608d0 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x5611c0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xe5aba0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xe5b3a8 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0xe5b870 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xef8eb0 error=0
- `com.ovip.afw.carinfo.DateTime` object=0xef3a10 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0xef6e68 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0xef7770 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- B4 NO_CLAIM (statusbar-frame-timeout): no matching non-black 1920x720 PPM and PNG from a shared-window swap
