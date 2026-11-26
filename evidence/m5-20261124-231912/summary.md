# W5 full-OS boot 20261124-231912

- result: **PARTIAL**
- stopped: `report-done+frame` after 60s
- image: `/Users/marko/Documents/peugeot/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-6ktdnooq`
- console: `/Users/marko/Documents/peugeot/evidence/m5-20261124-231912/console.log`

## Required markers

- report done: True
- failed units: 1
- mock vehicle ready: True
- HMI stream connected marker: True
- statusbar show requested: True
- statusbar attach LW/RW: True/True
- compose frames: 1
- crashes: 2
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1

## Failed units

- `ovip-sys-hmi-uifwksurfacemanager.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 7 (29030540 bytes)
- first seq: 0, last seq: 6
- first PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261124-231912/frame-first-seq0.ppm`
- last 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261124-231912/frame-last-1920x720-seq6.ppm`
- non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261124-231912/frame-1920x720-seq2-seq2.ppm`
- non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261124-231912/frame-1920x720-seq2-seq2.png`
- last non-black 1920x720 PPM: `/Users/marko/Documents/peugeot/evidence/m5-20261124-231912/frame-1920x720-seq6-seq6.ppm`
- last non-black 1920x720 PNG: `/Users/marko/Documents/peugeot/evidence/m5-20261124-231912/frame-1920x720-seq6-seq6.png`
- non-black frames: 5

## Crashes

- `sem_cfg` pid=1029 signal=6 pc=350314d0 lr=350314c4
- `SurfaceManager` pid=2248 signal=11 pc=360f3be4 lr=37674f30

## Problems

- HMIInternalApplication unit not READY: ('activating', 'start')
- SurfaceManager unit not active: ('failed', 'failed')
- com.contiautomotive.DisplayManager not owned
- SurfaceManager crash pid=2248 signal=11 pc=360f3be4 lr=37674f30
