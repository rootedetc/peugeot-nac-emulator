# Real-window compositor + real WHD status bars (NAC_RT_COMPOSE / NAC_RT_STATUSBAR_SHOW)

Status: **implemented and runtime-verified on this Mac (2026-11-23)** — this is
the "emulate the real OS UI, not a drawing" path. Everything the viewer shows
comes from the **stock firmware's own QML windows**; the bridge supplies only
the two things QEMU cannot: the missing winston/Vivante **compositor** and the
missing **screen-show trigger** (the one `CStatusLineManager` would issue).

> Read `HANDOFF.md` first. Related: `notes/REALTIME-EMU.md` (run/usage),
> `nac-exploit-lab (private)` (input/navigation), `nac-exploit-lab (private)`
> (the emulator settings page).

## 1. Why a compositor is needed (established constraint)

`qemu-system-arm -M sabrelite` has no display device and no Vivante GPU, so
`/dev/galcore` never exists and the stock compositor
(`wayland-viv-compositor`/`winston`) cannot run. The HMI's `minimalegl`
platform gives **every** `QQuickWindow` the same 1920x720 pbuffer at origin:
the factory 1280x720 content appears in the top-left corner, the 320x720 WHD
status-bar windows render on top of/behind it, and the car's winston placement
(the [WHD] zones in `ScreenAreas.ini`) is simply missing. That is why the
diagnostic stream used to show the carousel in a corner with no sidebars.

## 2. What is real now (and what the bridge does)

| Piece | Source | Bridge's role |
|---|---|---|
| Peugeot welcome, factory carousel `MenuPopup_GeneralMenuLogic` | real `HMIInternalApplication` QML | none (window pixels captured) |
| WHD frame/sidebar art (`FOND_trame_whd`, `statusbar_WHD_*_click`, icons) | real `ui-pixel-hd.tar.gz` → `/media/datastore/ui/HMIResources/Universes/Pixel_hd/...` | stages the real files into the guest (RAM/snapshot only) |
| Left/right status bars (`LWHDScreenUILogicZ5.qml`, `RWHDScreenUILogicZ5.qml`) | real registered screens of the HMI | asks the **stock** `uifwk::screens::ScreenManager::requestShow(ScreenID*)` for the registered `STATUSBAR_LEFT`/`STATUSBAR_RIGHT` IDs — the exact call `CStatusLineManager::showWHDStatusBar()` makes |
| Window stacking / zone placement | car's winston compositor (absent) | software compositor: keeps the last RGBA surface of each `QQuickWindow`, places the factory content (1280x720 item) at the stock WHD content origin **x=320** (`ScreenAreas.ini [WHD] FULLSCREEN=320 0 1280 720`), composites the real status-bar windows in place, drops stale pre-carousel surfaces (welcome) |

**No pixel is invented.** The opt-in `NAC_RT_WHDSHELL` mode (bridge-drawn
sidebars + "EMULATOR PAGE" screens, `run-shell-test.sh`) is a **diagnostic
only** and is OFF by default; it must not be presented as the OS.

## 3. Assets: the missing `image://ambiance` universe

`image://ambiance/...` resolves to
`/media/datastore/ui/HMIResources/Universes/<Universe><HD>/assets/images/<ambiance>/`.
The diagnostic image shipped no `Universes/` tree, so the WHD frame/status-bar
QML drew nothing. `tools/prepare_rt.py` now extracts **only the referenced
members** from the real `ui-pixel-hd.tar.gz` (414 MB archive, 12 files staged,
each verified PNG) into `emulator-rt/guest/assets/pixel-whd/`; `rt-start.sh`
copies them to the guest's `Pixel_hd` universe path when
`NAC_RT_STATUSBAR_SHOW=1`.

Evidence: background window `HMI_2121` render went from `nonblack=0` to
`nonblack=335891` after staging (real `FOND_trame_whd` frame art), and the
console prints `NAC_RT_WHD_ASSETS_STAGED=12`.

## 4. Showing the real sidebar screens (stock API call)

`HMIInternalApplication` registers `STATUSBAR_LEFT`/`STATUSBAR_RIGHT`
(`ScreenManager::registerScreen`, captured by the trace hook). When
`NAC_RT_STATUSBAR_SHOW=1` and the factory carousel has rendered once, the
bridge calls the exported stock
`_ZN5uifwk7screens13ScreenManager11requestShowEPNS0_8ScreenIDE` with the
captured `ScreenID`s. The HMI then loads and attaches the real QML:

```
NAC_RT_STATUSBAR_SHOW_REQUEST side=LW id=.. call=1 side=RW id=.. call=1 manager=..
NAC_HMI_TRACE requestShow name=LWHDScreenUILogicZ5.qml id=..
NAC_RT_WM_ATTACH_RECTS count=1 r0=0,0..-1,-1
NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_7 item=.. window=..
NAC_HMI_TRACE zoneShow item=.. zone=5 result=1
NAC_RT_STATUSBAR_ATTACH side=RW class=RWHDScreenUILogicZ5_QMLTYPE_33 item=.. window=..
```

This is class-verified, not a registration-order guess: an earlier version of
the hook printed a false `ATTACH side=LW name=LWHDScreenUILogicZ5` on the
welcome image; the current hook checks the item's real QMetaObject class and
otherwise prints `NAC_RT_STATUSBAR_ATTACH_MISMATCH`.

**Honest data limitation:** with no vehicle/status services, the group
contents of the sidebars (clock, outside temperature, climate, navigation,
phone) stay hidden/empty — that is exactly what the stock QML does when
`StatusLineApi`/`GroupProviderApi` report the groups unavailable (the QML
bindings quote `visible: temperatureGroup.isAvailable`,
`visible: StatusLineApi.isClimateGroupVisible`, …). What renders is the real
WHD frame art and the real status-bar QML/buttons; the *data-driven text is
absent because the backing services are absent*, not because the UI is fake.

## 5. Compositor details (`NAC_RT_COMPOSE=1`, default in `run-carousel.sh`)

- `QQuickWindow::afterRendering` hook attributes each swap to its window
  (`hmi_last_rendered`).
- Per window (max 8): last full-surface RGBA is stored top-down.
- Recompose on every swap: black canvas → background surfaces → welcome →
  factory content (its 1280x720 region placed at `x=(frame-content)/2`, i.e.
  320) → real LW/RW status-bar windows (already drawn at their QML x=0/1600)
  → popups. Non-black pixels of each window are composited over the lower
  layers (the stock QML draws its content on the dark frame; black is what the
  car's compositor leaves transparent).
- The composed frame is cached (`cached_frame`) so the script page's BACK
  restores the real composed screen, and it is sent as the same `NACF` stream.
- Stale surfaces: when the carousel (HMI_2115) renders, the welcome surface is
  dropped (`NAC_RT_COMPOSE_DROP role=welcome`) so its logo does not show
  through black gaps.
- Marker: `NAC_RT_COMPOSE=1 note=software-compositor-real-windows` and
  `NAC_RT_COMPOSE_FRAME n=.. surfaces=.. content=WxH@X,0`.

## 6. Clicking on the composed screen

Click coordinates are converted once to **content-local** coordinates
(`x - content_x0`, where `content_x0 = (frame_w - item_w)/2 = 320` at WHD)
before any hit test, and the carousel tile map is scaled by the *content*
rectangle (1280x720), not by the 1920 frame. This fixes the old dead zone: the
right column (Phone/Applications/Vehicle) is 1104..1600 in frame coordinates,
not 1176..1920. Tiles then run the genuine stock activation chain
(`setFocusIndex` + `activateCurrentFocusItem` → `BaseButton::activate` → its
QTimer → `released`/`clicked` → `CCarouselHandler::applicationChanged`), and
the bottom-left tile still opens the emulator `SETTINGS / PATCHES & PAYLOADS`
page (that page is bridge-rendered tooling by design, not the stock settings
app).

In compose mode the interactive nav TTL defaults to 12000 ms (bridge cap
15000; a stock app-switch can keep the GUI thread busy for seconds under TCG)
and the idle wake falls back from a stale carousel window to Qt's current
focus window and then to any live compositor window.

## 7. Markers added

| Marker | Meaning |
|---|---|
| `NAC_RT_WHD_ASSETS_STAGED=N` | real Pixel_hd universe members copied into the guest |
| `NAC_RT_STATUSBAR_SHOW_REQUESTED=1` | the stock requestShow trigger is armed |
| `NAC_RT_STATUSBAR_SHOW_REQUEST side=.. id=.. call=.. manager=..` | stock `ScreenManager::requestShow` called |
| `NAC_RT_STATUSBAR_ATTACH side=.. class=.. item=.. window=..` | real status-bar QML item attached (class-verified) |
| `NAC_RT_STATUSBAR_ATTACH_MISMATCH side=.. class=..` | an attach that is NOT the sidebar (never claimed as one) |
| `NAC_RT_WM_WINDOW window=.. rect=x,y WxH` / `NAC_RT_WM_ATTACH_RECTS` | stock window/attach geometry diagnostics |
| `NAC_RT_COMPOSE=1`, `NAC_RT_COMPOSE_FRAME`, `NAC_RT_COMPOSE_DROP` | compositor on / frame stats / stale surface dropped |

## 8. Files

| Path | Change |
|---|---|
| `emulator-rt/guest-src/nac_stream_bridge.c` | software compositor, real-window capture/store/recompose, content-local click mapping, stock `requestShow` trigger, nav wake fallback, TTL note |
| `emulator-rt/guest-src/nac_hmi_trace.h` | ScreenManager/ScreenID capture, real status-bar window capture, class-verified attach, QWindow geometry + attach-rect diagnostics |
| `tools/prepare_rt.py` | stage the 12 real Pixel_hd WHD members (verified PNGs) |
| `emulator-rt/guest/rt-start.sh` | copy the real WHD art into the guest `Pixel_hd` universe when the real status bars are requested |
| `tools/qemu_rt3.py`, `run-carousel.sh` | `NAC_RT_COMPOSE`, `NAC_RT_STATUSBAR_SHOW` plumbing + defaults (both ON for `./run-emu.sh`) |

## 9. Remaining real-OS gaps (honest)

1. **Real application screens** (Media/Phone/Navigation/Climate/Vehicle/Settings)
   are **separate native processes + systemd units** with their own QML and
   D-Bus services, drawn on wayland surfaces; `HMIInternalApplication` cannot
   host them. Clicking a tile runs the real stock `applicationChanged` and the
   master currently shows only its `PleaseWait` screen; the visible app screen
   needs those services/surfaces (see `HANDOFF.md` §8).
   **Measured consequence:** the first tile activation is delivered
   (`NAC_MENU_NAV_RESULT seq=1 tile=0 ok=1`, T2 run) and starts that stock
   app-switch wait; while the missing master/app services never answer, the
   HMI GUI thread stays inside that wait, so *later* tile activations queue as
   `NAC_MENU_NAV_REQUEST` without a delivery. Guest script-page clicks are unaffected
   (they are handled on the socket thread). Fixing this needs the real
   master/app services, not more bridge code.
2. The status-bar **group data** (clock/temperature/climate/…) needs the
   internal-app group plugins + their services; the QML correctly hides them
   when unavailable.
3. The compositor is a diagnostic substitute for winston: it composites the
   real windows but does not implement focus/zone input routing (touch is
   routed by the bridge as before).
