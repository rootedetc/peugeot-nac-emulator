# W5 full-OS boot 20261201-200137

- result: **PARTIAL**
- stopped: `rescue-shell` after 2s
- image: `/Users/marko/.local/share/opencode/worktree/b7cbce/f3-status-b3/emulator-rt/images/rt-stock-full.cpio.gz` (display=1)
- run dir: `/tmp/nac-b3-l27b`
- console: `evidence/statusline-2026-12-01/f3-b3-layout27-pushcheck-attempt2/console.log`

## Required markers

- report done: False
- failed units: 0
- mock vehicle ready: False
- HMI stream connected marker: False
- software compositor: False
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

## Problems

- NAC_FULLOS_REPORT_DONE missing (boot did not reach report)
- NAC_MOCK_VEHICLE_READY missing from the console
- NAC_RT_STREAM_CONNECTED missing from the console
- NACF stream never connected on port 5655
- B4 NO_CLAIM (rescue-shell): missing shared-layout marker
- HMIInternalApplication unit not READY: ('?', '?')
- SurfaceManager unit not active: ('?', '?')
- com.contiautomotive.DisplayManager not owned
