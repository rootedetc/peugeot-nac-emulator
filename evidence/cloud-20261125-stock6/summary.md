# W5 full-OS boot 20261125-172159

- result: **PARTIAL**
- stopped: `report-done` after 318s
- image: `/workspace/github__rootedetc__peugeot-nac-emulator/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-l085zwo0`
- console: `evidence/cloud-20261125-stock6/console.log`

## Required markers

- report done: True
- failed units: 6
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: True
- statusbar show requested: False
- statusbar attach LW/RW: False/False
- compose frames: 0
- crashes: 7
- names: org.freedesktop.DBus=1, org.ovip.uifwk=0, org.ovip.uifwk.hmilc=0, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=0, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `dlt.service` active=failed sub=failed
- `nac-broker.service` active=failed sub=failed
- `node-startup-controller.service` active=failed sub=failed
- `ovip-core-ssw-application-framework.service` active=failed sub=failed
- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed
- `ovip-sys-hmi-uifwkmasterprocess.service` active=failed sub=failed

## NACF stream

- connected: False
- frames: 0 (0 bytes)
- first seq: None, last seq: None
- first PPM: `None`
- last 1920x720 PPM: `None`
- non-black 1920x720 PPM: `None`
- non-black 1920x720 PNG: `None`
- last non-black 1920x720 PPM: `None`
- last non-black 1920x720 PNG: `None`
- non-black frames: 0

## Crashes

- `sem_cfg` pid=1065 signal=6 pc=35636924 lr=35636b44
- `ApplicationFwkC` pid=1097 signal=6 pc=35ea83a8 lr=35ea46f0
- `UIFwkMasterProc` pid=2288 signal=6 pc=364e4080 lr=364e3a4c
- `sh` pid=1057 signal=6 pc=3500c3fc lr=0003e9fc
- `HMIInternalAppl` pid=2210 signal=6 pc=35a97a90 lr=35eefd10
- `sh` pid=8712 signal=6 pc=3502f988 lr=0001564c
- `sh` pid=2842 signal=6 pc=3502f988 lr=0001564c

## Warnings

- no live HMIInternalApplication/HMISystemApplication (expected without --with-display; stock GL unavailable)
- NAC_RT_COMPOSE_FRAME marker missing (frame still required)
- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- D-Bus name not owned: org.ovip.uifwk
- UIFwkMasterProcess not running
- NAC_RT_STREAM_CONNECTED missing from the console
- NACF stream never connected on port 5555
- stock status bars not attached (LW/RW markers)
