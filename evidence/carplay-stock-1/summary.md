# W5 full-OS boot 20261127-063939

- result: **PARTIAL**
- stopped: `report-done` after 167s
- image: `/workspace/github__rootedetc__peugeot-nac-emulator/emulator-rt/images/rt-stock-full.cpio.gz` (display=0)
- run dir: `/tmp/nac-fullos-1guxvz9e`
- console: `evidence/carplay-stock-1/console.log`

## Required markers

- report done: True
- failed units: 6
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: False
- statusbar show requested: False
- statusbar attach LW/RW: False/False
- compose frames: 0
- crashes: 9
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

## Crashes

- `node-startup-co` pid=1061 signal=11 pc=3552aac8 lr=3552a938
- `sem_cfg` pid=1045 signal=6 pc=350314d0 lr=350314c4
- `ApplicationFwkC` pid=1078 signal=6 pc=34f493c8 lr=34f49c94
- `HMIInternalAppl` pid=1083 signal=6 pc=34f59910 lr=34f46de0
- `sh` pid=1040 signal=6 pc=3500c3fc lr=0003e9fc
- `UIFwkMasterProc` pid=2411 signal=6 pc=37597bd8 lr=3759313c
- `cat` pid=9166 signal=6 pc=3502fa1c lr=00015738
- `sh` pid=9156 signal=6 pc=00041a40 lr=000419e4
- `sh` pid=3140 signal=6 pc=3502f988 lr=0001564c

## Warnings

- no live HMIInternalApplication/HMISystemApplication (expected without --with-display; stock GL unavailable)

## Problems

- D-Bus name not owned: org.ovip.uifwk
- UIFwkMasterProcess not running
