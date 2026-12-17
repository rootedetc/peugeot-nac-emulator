# W5 full-OS boot 20261218-003342

- result: **PASS**
- stopped: `report-done` after 72s
- image: `/Users/marko/orca/workspaces/peugeot/w88-vibe-carplay-s3/emulator-rt/images/rt-stock-full.cpio.gz` (display=0)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-aca1u_ky`
- console: `evidence/w88-cwh-capture-2026-12-18-slot4/console.log`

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
- startup order edges: 32/32 present (3 other-lane)
- startup order contract: present
- startup order missing: (none)
- systemd ordering cycles: 0
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=1, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0; internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `bluetooth.service` active=failed sub=failed

## Crashes

- `CarPlayApplicat` pid=3892 signal=11 pc=37686820 lr=019d2a30
