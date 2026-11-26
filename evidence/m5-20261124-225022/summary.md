# W5 full-OS boot 20261124-225022

- result: **PASS**
- stopped: `report-done+frame` after 52s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-zjkngl23`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261124-225022/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1

## Failed units

- `ovip-sys-hmi-uifwksurfacemanager.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 2 (8294440 bytes)
- first seq: 0, last seq: 1
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261124-225022/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261124-225022/frame-last-1920x720-seq1.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261124-225022/frame-1920x720-nonblack-seq0.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261124-225022/frame-1920x720-nonblack-seq0.png`
