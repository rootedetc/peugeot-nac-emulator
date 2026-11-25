# W5 full-OS boot 20261125-233804

- result: **FAIL**
- stopped: `qemu-exit-0` after 88s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-n0ks32qv`
- console: `evidence/w6-stock-probe2/console.log`

## Required markers

- report done: False
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: True
- software compositor: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 1
- names: 
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: -

## Failed units

- (none)

## NACF stream

- connected: True
- frames: 7 (29030540 bytes)
- first seq: 0, last seq: 6
- first PPM: `evidence/w6-stock-probe2/frame-first-seq0.ppm`
- last 1920x720 PPM: `evidence/w6-stock-probe2/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `evidence/w6-stock-probe2/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `evidence/w6-stock-probe2/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `evidence/w6-stock-probe2/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `evidence/w6-stock-probe2/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1030 signal=6 pc=350314d0 lr=350314c4

## HmiAfwk QSF client lookup (HMI process)

- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1e794a8 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1e7bc00 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f09a60 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f0a160 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1f02930 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f12fd8 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x1f11ed8 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f14fa0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x1f15800 error=0
- `com.ovip.afw.HmiAfwk.CommandManagerInterface` object=0x1f191d0 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f1c320 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x1f30450 error=0
- `com.ovip.afw.ControlService.ControlServiceInterface` object=0x1fb30d8 error=0
- `com.ovip.afw.UserSwitchDetection.UserSwitchDetectionInterface` object=0x1fac960 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x28b04f0 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x28ab9c0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x28abae8 error=0
- `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` object=0x28aec68 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2977b28 error=0
- `com.ovip.afw.carinfo.DateTime` object=0x2972640 error=0
- `com.ovip.afw.HmiAfwk.InternalAppInterface` object=0x2975dc0 error=0
- `com.ovip.afw.HmiAfwk.SettingsInterface` object=0x29763d8 error=0

## Warnings

- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is ?/?; process/frame are live (READY not observed)

## Problems

- NAC_FULLOS_REPORT_DONE missing (boot did not reach report)
