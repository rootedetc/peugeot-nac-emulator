# Status line — shared-window composition and the grabWindow crash (lane note)

**Lane:** `zeron/orch-status-shared-window` · **Date:** 2026-12-06
**Scope:** replace the status-bar `QQuickWindow::grabWindow()` capture path with
composition of the real stock status QML in a shared 1920x720 window. No
firmware/QML/binary byte was changed; every QEMU run went through
`tools/qemu_gate.sh` with `snapshot=on`. `vehicle_tested=false`,
`installable=false`.

**One sentence:** the grabWindow crash is gone and the real stock status QML now
renders in a shared window that produces a captured 1920x720 frame, but the
shipped statusbar screen is destroyed before the clock/temperature data lands,
so the frame has no bright text and the merged readout is still `NO_CLAIM`.

## What changed (final code state)

| area | change | evidence |
|---|---|---|
| grab path | every `grabWindow()` entry is gated out when `NAC_RT_STATUSBAR_REPARENT=1` and `NAC_RT_STATUSBAR_SHARED_LAYOUT=1`; a one-line `NAC_RT_STATUSBAR_GRAB_SKIP` records the skip. The old `NAC_RT_GRAB_STATUSLINE=1` can be left set and still does no grab. | run5 console: `GRAB_SKIP`, no `NAC_RT_GRAB_AFTERREND`, no `NAC_RT_STATUSBAR_GRAB`; HMI unit active. |
| shared host | the first real WHD sidebar window is the stable 1920x720 host (the carousel window is transient and was destroyed in run2/run4). LW root at x=0, RW root reparented to x=1600; the carousel keeps its own window and the compositor stacks it at x=320. | `NAC_RT_STATUSBAR_SHARED_LAYOUT … host=statusbar-window`; live `NAC_RT_GROUP` windows on the host; run5 `shared_window_composition PASS`. |
| repaint | the GUI-thread tick only calls `QQuickWindow::update()` on the validated host; it never dereferences a stored statusbar item and validates the host against `QGuiApplication::topLevelWindows()` first. A stale host is not touched. | run2 `setParentItem` crash removed; run4 `QQuickWindow::update` crash removed. |
| data markers | read-only pass-through wrappers log `SettingsSharedMemory::getDateTimeDisp` and `getExtTemperatureConfig`; a `NAC_RT_TEMPGROUP_PROBE` logs the real `TemperatureGroup` availability/value slots. | run2/5 `getDateTimeDisp : TRUE`; run3/5 `getExtTemperatureConfig : 2` after the settings write. |
| lane baselines | opt-in stock AFW-native ApplicationFwkCore drop-in (`NAC_RT_AFW_NATIVE=1`, rebuilt shim `d0245bdd…`), stock DateTimeDisp seed, CarInfo DateTimeStatus pulse, early SettingsSharedMemory seed. | run5 image and console; `SettingsSharedMemory::getDateTimeDisp : TRUE`. |

## Verified runtime observations

- **No grabWindow crash in shared mode.** Run5 HMI unit active; `GRAB_SKIP`
  present; no grab marker. The earlier `terra-dt-disp-run1` stack
  (`QQuickWindow::grabWindow -> QOpenGLContext::makeCurrent`) did not recur.
- **Shared composition is real.** Run5 selected `frame-1920x720-seq5-seq5.png`
  (1920x720) from the shared-window swap; both group rows were live on the
  host. `statusline_acceptance.py` reports `shared_window_composition PASS`.
- **Clock gate consumed.** `SettingsSharedMemory::getDateTimeDisp : TRUE`;
  `display_type_exit/system_time_exit/time_format_exit/status_updated_exit`
  all `avail=0 valid=1`.
- **Temperature value reaches the settings interface late.**
  `getExtTemperatureConfig` was 0 while the group bound; the settings helper
  later wrote `avail=2 temp=185` (`getExtTemperatureConfig : 2` in run3/5).
- **Pixels are absent, not synthesized.** Both 0..90 bands of the selected
  real frame measure 0 bright pixels. No frame was edited or relabelled.

## Why it is still NO_CLAIM

The shipped statusbar screen is presented transiently in this lane: the host
`QQuickWindow` is created, attached, shown, renders once, then destroyed. The
clock/temperature data arrives after that render. Run5 is the clean end of
that path. A re-show keepalive (`NAC_RT_STATUSBAR_KEEPALIVE=1`, run7) recreated
the host but the HMI faulted before a frame marker; it is opt-in and not a
claim. The merged readout is blocked at `timegroup_validity` for the clock
(avail=0, valid=1) and at `master_consumption`/`timegroup_validity` for the
temperature (availability getter 0 when bound).

## Next discriminating observation

1. Keep the stock WHD statusbar screen alive while the data lands, or seed the
   clock availability/valid state and the temperature value **before** the
   first statusbar show, then capture the same shared-host frame.
2. For the clock byte specifically, pin why the shipped `TimeGroup::getTime`
   availability compare is not the DateTimeDisp gate (the valid byte is 1).
   Do not relabel the byte; either drive the stock availability path or record
   the exact structural blocker.
3. Only then re-run `tools/statusline_acceptance.py --require both` and require
   `avail=1 valid=1` plus text-like bright ink in both 0..90 bands.

Evidence: `evidence/statusline-2026-12-06/shared-window-run5/` (README,
`statusline-acceptance.txt`, selected PNG and console) and
`evidence/statusline-2026-12-06/shared-window-run1..7/` (all no-claims,
including the run2/4/7 crash discriminations). The board is unchanged.
