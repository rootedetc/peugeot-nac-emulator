# w6-offscreen-mac1 — offscreen QPA diagnostic (Task B): stock HMI runs, screen area unavailable

Owner-Mac gated boot, one QEMU (snapshot=on), stopped after the diagnostic
answer was captured (partial/labelled):
`NAC_RT_LUC_SKIP_NSC=1 NAC_RT_QPA_PLATFORM=offscreen NAC_RT_GROUP_DUMP=1
SIX_TILES=media`.

## What was observed

- The offscreen lane comes up as expected for the service stack:
  `NAC_RT_LUC_STACK_SKIPPED`, `NAC_RT_SIDEBAR_SERVICES_STARTED
  datetime=1 systemapp=1 carinfo=1 settingsapp=1`, all service hooks ran,
  `UIFwkMasterProcess` owns the master name and keeps running,
  `HMIInternalApplication` is alive (R state, CPU-busy).
- **But the stock HMI cannot find its screen area under offscreen** (new
  combined-lane QPA override in `rt-start.sh`; default lane unchanged):
  ```
  NAC_HMI_TRACE attached ... size=800.0x600.0 exposed=0
  NAC_RT_WM_WINDOW window=... rect=0,0 800x600
  NAC_HMI_TRACE zoneShow item=... zone=-2 result=0
  NAC_RT_SCREENAREA_UNAVAILABLE zone=-2
  ```
  It loops requesting `HMI_2121_BackgroundPanelLogic.qml` with windows
  created at the Qt offscreen default size (800x600) instead of the car
  WHD 1920x720 geometry; no `NAC_RT_COMBINED_CAROUSEL_READY`, no
  `NAC_RT_STATUSBAR_ATTACH`, no `NAC_RT_GROUP_DUMP` (the sidebars never get
  far enough to attach). No stream is expected under offscreen either.
- So the offscreen QPA does **not** give clean per-window rendering here: the
  display/ScreenManager path reports every zone unavailable before the
  status-bar windows exist. The earlier minimalegl lane is still the only one
  that reaches carousel + sidebar attach; its problem is only that the
  WHD sidebar `QQuickWindow`s share the one EGL surface and never paint.

## Task B status

Blocked with an exact reason, two independent renderers:

| path | result |
|---|---|
| minimalegl (stock lane) | carousel + sidebars attach, status-bar QML windows never get their own render pass; `grabWindow()`/XGetImage dead ends (already recorded) |
| offscreen QPA (this boot) | HMI runs but `zone=-2 / SCREENAREA_UNAVAILABLE`; no carousel/sidebar attach; not a viable route |

Acceptance (stock-lane PNG with real clock HH:MM + outside temperature text)
remains **unmet**. No emulator-drawn UI is claimed; nothing faked.

vehicle_tested=false, installable=false, installability_verified=false.
