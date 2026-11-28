# W5 full-OS boot 20261128-005234

- result: **PARTIAL**
- stopped: `report-done` after 287s
- image: `/workspace/github__rootedetc__peugeot-nac-emulator/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-1f3xa210`
- console: `evidence/p0-stock-sbx3/console.log`

## Required markers

- report done: True
- failed units: 5
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: True
- statusbar show requested: False
- statusbar attach LW/RW: False/False
- compose frames: 0
- crashes: 9
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=0, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `dbus.service` active=failed sub=failed
- `dlt.service` active=failed sub=failed
- `nac-broker.service` active=failed sub=failed
- `node-startup-controller.service` active=failed sub=failed
- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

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

- `sem_cfg` pid=1061 signal=6 pc=34f59910 lr=34f46de0
- `sh` pid=1051 signal=6 pc=3500c3fc lr=0003e9fc
- `HMIInternalAppl` pid=2118 signal=6 pc=34f59910 lr=34f46de0
- `date-and-time` pid=1203 signal=6 pc=350314d0 lr=350314c4
- `sh` pid=3103 signal=6 pc=3502f988 lr=0001564c
- `sh` pid=7649 signal=6 pc=34fdec68 lr=0003d88c
- `date-and-time` pid=6707 signal=6 pc=350314d0 lr=350314c4
- `date-and-time` pid=12788 signal=6 pc=350314d0 lr=350314c4
- `date-and-time` pid=16927 signal=6 pc=350314d0 lr=350314c4

## Warnings

- NAC_RT_COMPOSE_FRAME marker missing (frame still required)
- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- NAC_RT_STREAM_CONNECTED missing from the console
- NACF stream never connected on port 5555
- stock status bars not attached (LW/RW markers)
