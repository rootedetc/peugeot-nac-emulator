# W5 full-OS boot 20261124-222411

- result: **PARTIAL**
- stopped: `report-done` after 107s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-srqhbxgm`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261124-222411/console.log`

## Required markers

- report done: True
- failed units: 0
- mock vehicle ready: True
- HMI stream connected marker: False
- names: org.freedesktop.DBus=1, org.ovip.uifwk=0, org.ovip.uifwk.hmilc=0, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1

## Failed units

- (none)

## NACF stream

- connected: False
- frames: 0 (0 bytes)
- first seq: None, last seq: None
- first PPM: `None`
- last 1920x720 PPM: `None`
- non-black 1920x720 PPM: `None`
- non-black 1920x720 PNG: `None`

## Warnings

- no live HMIInternalApplication/HMISystemApplication (expected without --with-display; stock GL unavailable)

## Problems

- D-Bus name not owned: org.ovip.uifwk
- UIFwkMasterProcess not running
- NAC_RT_STREAM_CONNECTED missing from the console
- NACF stream never connected on port 5555
