# W5 full-OS boot 20261127-212717

- result: **PARTIAL**
- stopped: `report-done` after 115s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=0)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-zdgip52i`
- console: `evidence/p0-stock-mac3/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: False
- statusbar show requested: False
- statusbar attach LW/RW: False/False
- compose frames: 0
- crashes: 6
- names: org.freedesktop.DBus=1, org.ovip.uifwk=0, org.ovip.uifwk.hmilc=0, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `nac-broker.service` active=failed sub=failed
- `ovip-sys-hmi-uifwkmasterprocess.service` active=failed sub=failed

## Crashes

- `sem_cfg` pid=1065 signal=6 pc=350eba30 lr=350eb9f8
- `ApplicationFwkC` pid=1095 signal=6 pc=34f58c84 lr=34f48db4
- `UIFwkMasterProc` pid=3165 signal=6 pc=3779320c lr=3759a330
- `sh` pid=4167 signal=6 pc=3502f988 lr=0001564c
- `sh` pid=12673 signal=6 pc=3502f988 lr=0001564c
- `cat` pid=12787 signal=6 pc=34f44c98 lr=34f40d50

## Problems

- D-Bus name not owned: org.ovip.uifwk
- UIFwkMasterProcess not running
