# W5 full-OS boot 20261126-143756

- result: **PARTIAL**
- stopped: `timeout` after 7201s
- image: `/workspace/github__rootedetc__peugeot-nac-emulator/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-fullos-s5tx02sl`
- console: `evidence/w6-stock-cloud-20261126/console.log`

## Required markers

- report done: False
- failed units: 0
- mock vehicle ready: False
- HMI stream connected marker: False
- software compositor: True
- statusbar show requested: False
- statusbar attach LW/RW: False/False
- compose frames: 0
- crashes: 0
- names: 
- HmiAfwk states: -
- HmiAfwk missing logs: -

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
- last non-black 1920x720 PPM: `None`
- last non-black 1920x720 PNG: `None`
- non-black frames: 0

## Warnings

- NAC_RT_COMPOSE_FRAME marker missing (frame still required)
- software-compose path: stock wayland display units skipped; DisplayManager/DisplayConfiguration names are not claimed
- HMI unit is ?/?; process/frame are live (READY not observed)

## Problems

- NAC_FULLOS_REPORT_DONE missing (boot did not reach report)
- NAC_MOCK_VEHICLE_READY missing from the console
- NAC_RT_STREAM_CONNECTED missing from the console
- NACF stream never connected on port 5555
- stock status bars not attached (LW/RW markers)
