# B4 layout6 — internal-only shared layout + maps: NO_CLAIM

Command (240 s bound; `NAC_RT_STATUSBAR_COLUMNS` dropped, maps enabled):

```sh
NAC_RT_HMI_MAPS=1 NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 \
  NAC_RT_STATUSBAR_SHARED_LAYOUT=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --timeout 2400 --frame-wait 240 --evidence evidence/statusline-b4-shared-layout6
```

## Result

G3 NO_CLAIM. Staging `NAC_FULLOS_HMI_ASSETS_GROUPS=internal-only` (the three
external group plugins were not staged), no attach/reparent/shared-layout
markers, no `NAC_RT_GROUP` rows, `frames=0`, no PNG.

- The external group plugins are exonerated: with only the internal
  clock/temperature provider the HMI still exits 1
  (`ovip-sys-hmi-uifwkappprocess.service: main process exited, code=exited,
  status=1/FAILURE` at console.log:1076).
- Flood unchanged: 4,292 `Time has been changed` lines.
- The maps deliverable is MISSING: zero `NAC_HMI_MAPS` lines, and zero output of
  any kind from the HMI process (no bridge lines, no Qt messages), although the
  same stock lane prints the bridge's `NAC_RT_STREAM_CONNECTED` line when the HMI
  does start (`w6-stock-stable3`). The app either dies before the preload
  constructor runs or its stderr is detached in this configuration.

## Correlation across the stock-lane evidence (offline, no boot)

SMP is not the discriminator: stock-lane SMP=4 runs with the HMI up and frames
exist (`p0-stock-mac1..7`, `carplay-stock-mac1..3`).

Staging is not the discriminator: `internal-only` runs are up in dozens of
recorded runs (`w6-stock-stable3`, `w6-stock-grab1..3`, `m5-*`, `p0-stock-mac*`).

What the B4 runs uniquely add is the kernel flag `nac.statusbar_b4=1` and the
`NAC_RT_STATUSBAR_SHARED_LAYOUT=1` environment line. Every B4 run recorded so far
carries both and has failed; no stock-lane run without that pair has failed for
this reason.

## Next single-variable runs (not started)

1. `NAC_RT_STATUSBAR_SHARED_LAYOUT=1` without `nac.statusbar_b4=1`.
2. `nac.statusbar_b4=1` without the shared-layout environment.

Both keep the 240 s bound and the internal-only staging. Instrumentation now in
place for either run: maps are written to `/dev/console` directly (not stderr),
and `report.sh` prints `NAC_FULLOS_HMI_UNIT prop=…` for ExecStart, Environment,
User, StandardError, StandardOutput and NotifyAccess, which separates "flag not
applied" from "app dies instantly".
