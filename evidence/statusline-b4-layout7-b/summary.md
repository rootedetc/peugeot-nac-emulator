# W5 full-OS boot 20261128-210728

- result: **PARTIAL**
- stopped: `report-done` after 240s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/falcon-runtime/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-vdtubt25`
- console: `evidence/statusline-b4-layout7-b/console.log`

## Required markers

- report done: True
- failed units: 2
- mock vehicle ready: True
- HMI stream connected marker: False
- software compositor: True
- statusbar show requested: False
- statusbar attach LW/RW: False/False
- compose frames: 0
- crashes: 4
- names: org.freedesktop.DBus=1, org.ovip.uifwk=1, org.ovip.uifwk.hmilc=1, com.ovip.uifwk.internalApplicationService=0, org.genivi.NodeStateManager=1, org.freedesktop.systemd1=1, com.contiautomotive.InfrastructureServices.DateAndTime=1, com.contiautomotive.carinfo=1, com.ovip.carplay.CarPlayQtService=0, com.contiautomotive.DisplayConfigurationService=0, com.contiautomotive.DisplayManager=0, com.ovip.afw.ApplicationExecutionControl=1, com.contiautomotive.sensor=1, com.contiautomotive.sensorserver=1
- HmiAfwk states: internal=0 settings=0 com=0
- HmiAfwk missing logs: internalapp=0 settings=0 datetime=0

## Failed units

- `nac-broker.service` active=failed sub=failed
- `ovip-sys-hmi-uifwkappprocess.service` active=failed sub=failed

## NACF stream

- connected: True
- frames: 0 (420 bytes)
- first seq: None, last seq: None
- first PPM: `None`
- last 1920x720 PPM: `None`
- non-black 1920x720 PPM: `None`
- non-black 1920x720 PNG: `None`
- last non-black 1920x720 PPM: `None`
- last non-black 1920x720 PNG: `None`
- non-black frames: 0

## Crashes

- `sem_cfg` pid=1065 signal=6 pc=354206a8 lr=353c8ee0
- `sh` pid=12703 signal=6 pc=3502f988 lr=0001564c
- `cat` pid=12857 signal=6 pc=34f585fc lr=34f50704
- `sh` pid=2794 signal=6 pc=3502f988 lr=0001564c

## Warnings

- NAC_RT_COMPOSE_FRAME marker missing (frame still required)
- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is failed/failed; process/frame are live (READY not observed)

## Problems

- NAC_RT_STREAM_CONNECTED missing from the console
- NACF stream connected but no non-black 1920x720 frame (frames=0)
- stock status bars not attached (LW/RW markers)
