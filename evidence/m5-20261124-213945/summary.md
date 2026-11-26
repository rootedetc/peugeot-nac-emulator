# W5 full-OS boot 20261124-213945

- result: **PARTIAL**
- stopped: `report-done` after 116s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=0)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-cgm5l7kq`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261124-213945/console.log`

## Required markers

- report done: True
- failed units: 2
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1

## Failed units

- `ovip-core...y-manager.service` active=failed sub=failed
- `ovip-sys-...cemanager.service` active=failed sub=failed

## Problems

- systemd is-system-running not running/degraded: ['unknown']
- NAC_FULLOS_BUS_READY missing
