# W5 full-OS boot 20261129-224856

- result: **PASS**
- stopped: `qemu-exit--9` after 549s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-wireless/emulator-rt/images/rt-stock-full.cpio.gz` (display=0)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-nu2mcb5k`
- console: `evidence/carplay-wireless-fleet-2026-11-29/run-1/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: False
- statusbar show requested: False
- statusbar attach LW/RW: False/False
- compose frames: 0
- crashes: 2
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `carplay-wireless-harness.service` active=failed sub=failed

## Crashes

- `CarPlayApplicat` pid=3729 signal=11 pc=37686820 lr=006f7708
- `DisplayConfigur` pid=1224 signal=6 pc=350314d0 lr=350314c4
