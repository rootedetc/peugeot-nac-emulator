# W5 full-OS boot 20261128-004341

- result: **PARTIAL**
- stopped: `report-done` after 325s
- image: `/workspace/github__rootedetc__peugeot-nac-emulator/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-p9e327zw`
- console: `evidence/p0-stock-sbx2/console.log`

## Required markers

- report done: True
- failed units: 4
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: True
- statusbar show requested: False
- statusbar attach LW/RW: False/False
- compose frames: 0
- crashes: 6
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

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

- `node-startup-co` pid=1074 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1061 signal=6 pc=34f59910 lr=34f46de0
- `sh` pid=1053 signal=6 pc=3500c3fc lr=0003e9fc
- `HMIInternalAppl` pid=2335 signal=6 pc=34f493c8 lr=34f49c94
- `sh` pid=7806 signal=6 pc=3500c400 lr=0003e9fc
- `sh` pid=3216 signal=6 pc=3502f988 lr=0001564c

## Warnings

- NAC_RT_COMPOSE_FRAME marker missing (frame still required)
- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- NAC_RT_STREAM_CONNECTED missing from the console
- NACF stream never connected on port 5555
- stock status bars not attached (LW/RW markers)
