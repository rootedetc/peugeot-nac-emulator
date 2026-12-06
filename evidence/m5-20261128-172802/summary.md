# W5 full-OS boot 20261128-172802

- result: **PARTIAL**
- stopped: `report-done` after 161s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-carplay-profiles/emulator-rt/images/rt-stock-full.cpio.gz` (display=0)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-_tlm95q0`
- console: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-carplay-profiles/evidence/m5-20261128-172802/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: False
- statusbar show requested: False
- statusbar attach LW/RW: False/False
- compose frames: 0
- crashes: 1
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## Crashes

- `CarPlayApplicat` pid=28405 signal=11 pc=37686820 lr=005d9e18

## Problems

- UIFwkMasterProcess not running
