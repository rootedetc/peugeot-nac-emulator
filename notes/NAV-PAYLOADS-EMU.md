# Native carousel navigation + payload page in the emulator (NAC_RT_NAVIGATE)

> Index / current state / gotchas: **`HANDOFF.md`** at the workspace root.
> RE record for the UiKit/Qt ABI this builds on: **`notes/NAC-CAROUSEL-INPUT-ABI.md`**.
> Payload page architecture and why input runs on the stream thread:
> **`notes/PAYLOAD-MENU-EMU.md`**.
> Status: **runtime-proven** (2026-11-22/23, this Mac): `./run-nav-test.sh`
> prints **`NAV WITNESS PASS`**, exit 0, with 4/4 requests delivered on the
> GUI thread, `applicationChanged` count growing 0->3 and **zero**
> `NAC_RT_HMI_EXIT=139`. The idle-delivery blocker was fixed by a
> `QWindow::requestUpdate()` wakeup (see §3.3). See "Verification status" at
> the end.

## 1. What changed for the user

In the interactive emulator (`./run-emu.sh`, `./run-carousel.sh`) a click on a
factory carousel tile now drives the **genuine stock navigation path**: the HMI
focuses that tile and activates it exactly like a rotary-knob press, which runs
the tile's QML `onClicked` handler and therefore
`CCarouselHandler::applicationChanged(<app>)` — the master-client app switch.

| Click | Before | Now (default `run-emu.sh`) |
|---|---|---|
| Media / Navigation / Phone / Apps / Drive tile | hint line on the carousel frame | stock focus + activation of that tile on the Qt GUI thread |
| bottom-left tile (labelled **Climate** in this build) | opens `SETTINGS / PATCHES & PAYLOADS` | unchanged: still opens the payload page (and you can navigate first, then open it) |
| a row on the payload page / BACK | toggles the payload / returns | unchanged |

Set `NAC_RT_PAYLOAD_MENU=2` to hand the payload page its own small blue triangle
button in the bottom-left corner instead: then **all six** factory tiles
navigate (including the Settings/Climate tile) and the page is reached from the
corner button. In both modes BACK returns to the carousel.

Honest scope: the *visible* app switch (HMI → Media/Radio/Phone screen) is
**not** expected in this diagnostic boot. See §8.

## 2. Environment

| Variable | Values | Meaning |
|---|---|---|
| `NAC_RT_NAVIGATE` | unset/`0` (default), `1` | Opt-in. With it unset the bridge behaves exactly as before this change (the automated carousel/menu/WHD witnesses keep their old code path). Only honoured together with an interactive `NAC_RT_PAYLOAD_MENU`. |
| `NAC_RT_PAYLOAD_MENU` | `0`, `1` (default in `run-carousel.sh`), `2` | `1` = bottom-left tile owns the payload page. `2` = the page owns a 44 px bottom-left button and every tile navigates. Any non-zero value also enables the interactive input thread (`NAC_PAYLOAD_MENU_ENABLED level=N`). |
| `NAC_RT_NAV_TICK_MS` | 10…1000, default 60 | GUI-side cooldown: minimum time between two tile activations, and the first re-arm delay of the GUI-side timer chain. |
| `NAC_RT_NAV_TTL_MS` | 100…5000, default 1500 | A request older than this when the GUI thread finally sees it is dropped as `NAC_MENU_NAV_STALE` instead of acting on a click the user has long stopped waiting for. |

`tools/qemu_rt3.py` whitelists and validates all of them (`NAC_RT_NAVIGATE`
must be `0`/`1`, the two delays are range-checked, `NAC_RT_PAYLOAD_MENU` must be
`0`/`1`/`2`), `emulator-rt/guest/rt-start.sh` passes them into the HMI `env`
line, and `run-carousel.sh` sets `NAC_RT_NAVIGATE=1` with
`NAC_RT_PAYLOAD_MENU=1`. `run-carousel-test.sh`, `run-menu-test.sh`,
`run-whd-test.sh` deliberately **do not** set `NAC_RT_NAVIGATE`.

## 3. Why this design (the constraint that shaped it)

1. **Raw QML mouse events never reach a tile.** The compiled `Screen` root
   (`MenuPopup_GeneralMenuLogic_QMLTYPE_27`) accepts and consumes window-level
   mouse events by design (UiKit's own doc string: *"A fullscreen MouseArea
   prevents any corresponding signals from reaching through the Screen"*). In
   the car, touch arrives via `winston → InputEvents → CCarouselHandler::
   sltInputCommandReceived`; that service does not exist under QEMU. So a click
   can only be completed through the stock **non-touch (rotary knob)** channel.
   The bridge therefore does **not** try to make the press reach the tile
   `MouseArea`, and it never calls `QMetaObject::activate(clicked)` directly —
   it calls the exported stock API.
2. **The stock chain must run on the Qt GUI thread.** `BaseButton::activate()`
   starts the button's own ~50 ms `QTimer` (`this+0x70`) and emits signals; the
   interactive build deliberately keeps the socket thread out of Qt widget
   work. Hence: socket thread → newest-wins request slot → GUI thread drains
   it.
3. **The HMI goes idle.** The factory scene stops calling `eglSwapBuffers`
   seconds after the carousel opens, so swaps alone are not a reliable tick.
   Three GUI-thread entry points are used (all additive, all env-gated):
   * `eglSwapBuffers` (before the frame is streamed),
   * an interposed **`QCoreApplication::sendPostedEvents(QObject*, int)`**
     (exported by this rootfs' `libQt5Core.so.5.5.0`, verified with
     `nm -D`; pass-through via `dlsym(RTLD_NEXT, …)`, real pointer resolved
     lazily and only used when non-null — the factory HMI calls it from its own
     event loop). **Measured caveat:** this build's GUI event loop reaches the
     *private* dispatcher entry, so the hook mostly fires from worker threads
     and is rejected with `NAC_MENU_NAV_NOT_GUI_THREAD`; it stays a fallback,
     not the wakeup,
   * **`QWindow::requestUpdate()` on the live carousel window, called from the
     NACI socket thread right after a request is published** (the actual
     idle-delivery fix). It only posts `QEvent::UpdateRequest` (thread-safe by
     Qt design); the GUI thread then renders one frame under
     `QSG_RENDER_LOOP=basic`, swaps, and `eglSwapBuffers` drains the request
     slot on the GUI thread. No Qt widget work runs on the socket thread, and
     **no `QTimer::singleShot(ms, 0, slot)` is used**: that null-receiver
     string-slot arm crashed the HMI in `QTimerInfoList::activateTimers`
     (`NAC_RT_HMI_EXIT=139`), so `nav_arm()` stays disabled and only logs
     `NAC_MENU_NAV_NO_TIMER` once. The wake is rate-limited to one per
     `NAC_RT_NAV_TICK_MS` window; if the window cannot be validated the bridge
     logs `NAC_MENU_NAV_NO_WAKE reason=` instead of staying silent.

   **Observed latency**: one frame render + one GUI pass after the click; the
   successful witness measured `age_ms=538/187/1017/531` per request (TTL
   1500 ms). Under TCG a GUI pass can take seconds of wall time; the TTL is
   guest-monotonic, so it does not expire just because the host is slow.
4. **UiKit lives in the QML engine's local dlopen scope.** All UiKit symbols are
   resolved through `dlopen(path, RTLD_LAZY|RTLD_NOLOAD)` only — never
   `RTLD_DEFAULT`, never `RTLD_NEXT`, and **no UiKit member is interposed**
   (interposing them with `RTLD_NEXT` pass-throughs silently deadens the whole
   stock chain — see `notes/NAC-CAROUSEL-INPUT-ABI.md` §7).

## 4. The chain, step by step

```
NACI press/release (host click)
  └─ socket thread  menu_action(): carousel tile and not bottom-left-with-page
        ├─ carousel_tile_at(x,y)        SD tile map scaled to the live frame
        └─ nav_request(tile,px,py)      NAV_MENU_NAV_REQUEST tile=T seq=N px= py=
           └─ nav_wake_gui()            first request of a burst arms the timer
GUI thread (eglSwapBuffers | sendPostedEvents | nav timer slot)
  └─ deliver_nav_requests()
        ├─ cooldown gate                one activation per NAV_TICK_MS window
        ├─ take slot (seq mismatch)     newest wins, older ones are replaced
        ├─ TTL check                    -> NAC_MENU_NAV_STALE (dropped)
        ├─ NAC_MENU_NAV_DELIVER
        └─ nav_activate_tile()
              ├─ hmi_carousel_item present, hmi_carousel_hidden == 0
              ├─ UiKit via RTLD_NOLOAD: setFocusIndex, focusableItemsCount,
              │  focusableItem, activateCurrentFocusItem, (BaseButton::activate)
              ├─ focusableItemsCount bounds + null item
              ├─ hmi_item_inside_window(): item visible/enabled? item->window()
              │  == carousel window? item rect and event point inside the window?
              ├─ BaseScreen::setFocusIndex(item, tile)
              ├─ BaseScreen::activateCurrentFocusItem()   <- stock knob press
              │     └─ focusableItem(focus) -> BaseButton::activate()
              │           └─ QTimer::start(~50ms) -> onActivationTimeout()
              │                 -> released + clicked -> QML onClicked
              │                 -> CCarouselHandler::applicationChanged(app)
              └─ wait up to 400 ms(guest) for the fromUtf8 witness counter
                 to grow, else NAC_MENU_NAV_NO_ACTIVATE / NAV_FAIL
```

`applicationChanged` is counted, not just observed: the trace header keeps
`hmi_application_changed_count` (incremented in the `QString::fromUtf8_helper`
witness when the literal `0x37937230` appears) and the nav driver compares the
counter before/after the activation. That is a *positive* proof that the click
reached the stock handler — a silent no-op can never be reported as success.

## 5. Markers (guest console)

| Marker | Meaning |
|---|---|
| `NAC_MENU_NAV_ENABLED tick_ms=… ttl_ms=… payload_menu=N …` | nav driver active (once) |
| `NAC_MENU_NAV_REQUEST tile=T seq=N px=X py=Y` | socket thread published a tile request |
| `NAC_MENU_NAV_WAKE seq=N window=… via=requestUpdate n=N` | **new**: the socket thread posted a `QWindow::requestUpdate()` present request that will make the GUI thread drain the slot |
| `NAC_MENU_NAV_NO_WAKE reason=no_window\|stale_window\|no_api` | **new**: no present request could be posted (validated window missing, or the `requestUpdate` symbol is unavailable); the click is not delivered |
| `NAC_MENU_NAV_LOGIN seq=N` | first GUI-thread pass coalesced an earlier request |
| `NAC_MENU_NAV_DELIVER seq=N tile=T px py age_ms=` | GUI thread took the request |
| `NAC_MENU_NAV_RESULT seq=N tile=T ok=1 application_changed=C` | stock activation succeeded, counter proof |
| `NAC_MENU_NAV_RESULT … ok=0 why=<reason>` | activation refused/failed |
| `NAC_MENU_NAV_STALE seq=N tile=T age_ms= ttl_ms=` | request older than the TTL |
| `NAC_MENU_NAV_NO_SCREEN` / `NAV_<reason>` | see the `why=` values below |
| `NAC_MENU_NAV_NO_TILE`, `NAC_MENU_NAV_NO_ITEM` | focusableItems bounds / null tile |
| `NAC_MENU_NAV_NOT_SHOWN tile=T item=P` | tile not hit-testable (hidden/disabled/other window/outside) |
| `NAC_MENU_NAV_NO_ACTIVATE` | `setFocusIndex`+activate ran but `applicationChanged` never fired |
| `NAC_MENU_NAV_NO_API uikit=plugin_not_loaded\|symbols_missing` | RTLD_NOLOAD handle or symbols missing |
| `NAC_MENU_NAV_FAIL tile=T why=…` | the one-line failure marker (also painted on screen) |
| `NAC_MENU_NAV_NO_TIMER` | `QTimer::singleShot(0,…)` unavailable; swap/heartbeat used |
| `NAC_MENU_NAV_POS check=window …` | item/window geometry used for the hit-test check |
| `NAC_HMI_TRACE activate tile=T count=N item=P class=… window=…` | stock focus/activate entry |
| `NAC_HMI_TRACE applicationChanged native body reached count=N` | stock handler ran (counter) |
| `NAC_QT_PRESSED_STATE pressed=… timer_remaining=…` | tile button state after activation |
| `NAC_QT_TIMER_START timer=…(tile activation timer)` | the button's own QTimer started |
| `NAC_QT_SIGNAL4 … index=6/1/2` | pressedChanged / released / clicked ladder |

`why=` values: `no_screen` (carousel screen never captured), `hidden` (stock
zone machinery hid it), `no_api` (UiKit), `no_tile`, `no_activation`,
`not_shown`, `bad_tile`.

**Never silent.** Every failure also paints one line on the carousel frame
(`NAVIGATION: …`) by streaming the cached frame with an overlay, so an
interactive user always sees what happened even when no log is being watched.

## 6. Window validation diagnostics (older path, kept)

Raw Qt mouse injection is still guarded exactly as before (address-only
`QGuiApplication::topLevelWindows()` check, then a fresh `focusWindow()`, then a
safe drop). Two additions:

* both candidate `QList` layouts are dumped once
  (`NAC_RT_TOPLIST data=… begin= end= want= found=`, per-entry lines, and
  `NAC_RT_TOPLIST_LAYOUT A(index) … B(as pointers) …`), so a layout surprise
  shows up immediately instead of being read as "window gone";
* the old `NAC_RT_INJECT_STALE` marker now says it means *"not found for
  injection"*. The marker string is **unchanged** (witnesses match on it).

The nav driver does not depend on that list at all: it validates through
`hmi_carousel_item` (UiKit) and the item's own `window()`/rect instead.

## 7. Witness: `./run-nav-test.sh` → `tools/nav_witness.py`

```sh
./run-nav-test.sh                    # WHD 1920x720 (default), ~10-20 min TCG
NAC_RT_W=800 NAC_RT_H=480 ./run-nav-test.sh    # SD
NAC_WITNESS_NAV_WAIT=45 ./run-nav-test.sh      # slower host: longer per-click wait
```

It wraps `run_visible_emu` (real AppKit viewer, real guest) and clicks, in
order: **Media**, **Navigation**, **Phone**, then the bottom-left tile (payload
page), the first payload row, BACK, and finally **Phone** again (navigation
after the payload round trip). Coordinates are the SD 800×480 tile centres
mapped onto the received frame (`x*W/800`, `y*H/480`), so the same script works
at WHD and SD.

`PASS` ("NAV WITNESS PASS", exit 0) requires all of:

1. `NAC_MENU_NAV_ENABLED`, and at least one `NAC_MENU_NAV_REQUEST`;
2. at least one `NAV_DELIVER` and one `NAV_RESULT … ok=1` **per clicked tile**;
3. `NAC_HMI_TRACE activate tile=N` for the stock path;
4. QTimer/activation evidence (`NAC_HMI_TRACE BaseButton::activate`,
   `NAC_QT_TIMER_START`, or the pressedChanged/released/clicked signal ladder)
   **and** the `applicationChanged` counter increased;
5. the payload page still opens, a payload row still applies
   (`NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0`), BACK returns;
6. **no** `NAC_MENU_NAV_FAIL`, **no** `NAC_RT_HMI_EXIT=139` / `NAC_RT_CRASH`.

Evidence: `/tmp/nac-nav-{carousel,menu,toggled,back}.ppm` and the run's
`console.log`. TCG timing: 30 s per click (`NAC_WITNESS_NAV_WAIT`), 900 s overall
deadline.

Clicks are sent **paced** (`ViewerServer.queue_click_burst`, move/press/release
in three separate guest reads ~35 ms apart). Reason: the bridge's socket thread
parses all complete NACI records it finds in one 16-byte buffer in a single
iteration, so three coalesced packets would arrive as press+release while the
30 Hz frame pacing still holds the thread in `usleep()` — the press would never
be recorded and the click would be lost. A real human click is always separated
by tens of milliseconds. This is a host-side transport helper; the guest is
unchanged, and the existing witnesses keep using the plain `queue_input` path.

## 8. Limits / unknowns (do not overstate)

1. **The visible app switch is still not expected.** `applicationChanged` runs
   and makes its `HMIMasterClientLib` vtable call, but the master in this
   diagnostic boot is only partially provisioned: the DisplayManager/Surface
   services now start (`NAC_RT_DISPMGR_READY`, `NAC_RT_DISPCFG_READY`) yet the
   master→HMI screen switch was never observed. **Observed in the passing run:**
   right after the third activation the stock
   `ONOFF_0017_PleaseWait.qml` screen attaches (`/tmp/nac-visible-av9ggkct/
   console.log:634-638`) — the app-switch wait screen — and then nothing further,
   because the Media/Phone application itself is not running in this boot. A
   successful run proves the *HMI-side* navigation path, not that Media/Phone
   actually appears.
2. **Raw QML mouse events are still consumed by the stock `Screen` root.** The
   tile is *selected* through the knob-equivalent API; the true in-vehicle
   `winston → InputEvents` channel is still not simulated (that remains the
   last fidelity gap, see `notes/NAC-CAROUSEL-INPUT-ABI.md` §15).
3. **Top-level window probing caveat.** The `topLevelWindows()` probe is an
   address-only comparison under an ABI pinned from disassembly; it is used only
   by the older raw-injection guards for diagnostics. The nav driver uses the
   UiKit item + `QQuickItem::window()` instead, and treats "unknown" as
   "do not filter" (never as a reason to activate blind *and* never as a
   failure). Both candidate QList layouts are printed once to keep that honest.
4. **Item geometry offset is inferred.** `hmi_item_inside_window()` reads the
   item's offset-to-window at `QQuickItem+0x16c` and its size at `+0x17c`
   (layout reasoned from the ARM32 QObject/QQuickItem member order, **not**
   verified on the target). Every use is logged (`NAC_MENU_NAV_POS
   check=window … sane=`) and the consequences are bounded: a wrong offset can
   only produce a false "outside" for a tile-aligned event point, which is a
   refusal (with `NAV_NOT_SHOWN` + on-screen hint), never a wrong activation
   and never a crash. If a run reports `sane=0` or `NAV_NOT_SHOWN` with the
   click coordinates visibly on the tile, re-derive the offset and adjust.
5. **`sendPostedEvents` interposition** is a pass-through of a `libQt5Core`
   PLT-imported symbol (the same technique already used for
   `QMetaObject::activate`, `QTimer::start`, `fromUtf8_helper`). If a future
   build inlines the call, the hook simply does not fire and delivery falls
   back to swaps + the QTimer arm (all three are independent).
6. **The bottom-left tile is "Climate" in this firmware build**; with
   `NAC_RT_PAYLOAD_MENU=1` it is the Patches page, so that tile cannot navigate.
   Use `NAC_RT_PAYLOAD_MENU=2` to navigate it too.
7. The payload page after BACK is a bridge-painted frame of the cached
   carousel; a real app switch may later replace it with a genuine screen (or
   not — see 1).
8. Version-specific offsets (`CCarouselHandler+0x15c`, literal `0x37937230`,
   BaseButton timer at `+0x70`, moc index table) are pinned to
   **44.07.33.32** and must be re-derived for any other firmware.

## 9. Files

| Path | Change |
|---|---|
| `emulator-rt/guest-src/nac_stream_bridge.c` | nav request slot + GUI-thread driver (`nav_*`), `NAC_RT_PAYLOAD_MENU=2` page button, `sendPostedEvents` interposition, improved `topLevelWindows` diagnostics, shared `live_input_window()`/`carousel_tile_at()` |
| `emulator-rt/guest-src/nac_hmi_trace.h` | `hmi_carousel_hidden` (set/cleared in the `ZoneManager::hide*`/`requestShow`/`WindowManager::attach` hooks), `hmi_application_changed_count` + `count=` in the `applicationChanged` line, `hmi_item_inside_window()` |
| `tools/qemu_rt3.py` | whitelist + validation for `NAC_RT_NAVIGATE`, `NAC_RT_NAV_TICK_MS`, `NAC_RT_NAV_TTL_MS`; `NAC_RT_PAYLOAD_MENU` must be `0`/`1`/`2` |
| `emulator-rt/guest/rt-start.sh` | passes the three nav variables into the HMI `env` |
| `run-carousel.sh` | sets `NAC_RT_NAVIGATE=1` (+ `NAC_RT_PAYLOAD_MENU` now overridable, default 1) |
| `run-nav-test.sh`, `tools/nav_witness.py` | **new** nav witness |
| `tools/rt_viewer.py` | `ViewerServer.queue_click_burst()` (paced clicks; unused by the older witnesses) |
| `notes/NAV-PAYLOADS-EMU.md` | this file |

## 10. Verification status

Static (done while the emulator lock was held):

* `nac_stream_bridge.c` compiles with the exact `tools/prepare_rt.py`
  `build_bridge()` flags (`zig cc -target arm-linux.3.10.0-gnueabihf.2.18
  -mcpu=cortex_a9 -Os -fno-stack-protector -nostdlib -fno-unwind-tables
  -fno-asynchronous-unwind-tables -fPIC`), **both** normal and
  `-DNAC_RT_MINIMAL`, and links with the same `zig ld.lld` line; zero warnings
  with `-Wall -Wextra` beyond the two that already existed.
* `_ZN16QCoreApplication16sendPostedEventsEP7QObjecti` and
  `_ZN10BaseScreen24activateCurrentFocusItemEv` verified with `nm -D` in this
  rootfs' `libQt5Core.so.5.5.0` / `libdeclarative_uikitplugin.so.1.0.0`.
* `python3 -m py_compile` on `tools/qemu_rt3.py`, `tools/nav_witness.py`,
  `tools/rt_viewer.py`; `sh -n` on every run script; `qemu_rt3.py`'s new
  validation exercised directly (bad values rejected, good values pass).
* `queue_click_burst()` exercised against a real `ViewerServer` + socket: three
  separate 13-byte `NACI` records are emitted.
* the witness' console parsing and PASS/FAIL decision exercised on synthetic
  console logs (PASS with a full chain, FAIL when a marker is removed).
* a host-side model of the slot/cooldown/TTL/coalescing logic was simulated
  (newest-wins, one activation per tick, stale rejection after the TTL).

New at the load level: the only symbol this change *adds* to the preload's
export table is `_ZN16QCoreApplication16sendPostedEventsEP7QObjecti`; the set of
undefined symbols the .so imports is **identical** to the previously shipped
`libNacStreamBridge.so`, so nothing new is required at load time. The idle
wakeup adds no interposition at all (it calls the stock exported
`_ZN7QWindow13requestUpdateEv`, verified present in
`libQt5Gui.so.5.5.0`).

**Runtime — PASS (2026-11-22 23:5x, this Mac, WHD 1920x720 default):**

```sh
NAC_RT_MINIMAL=1 /usr/bin/python3 tools/prepare_rt.py
NAC_RT_SKIP_BUILD=1 ./run-nav-test.sh      # -> NAV WITNESS PASS, exit 0
```

Evidence: test log `/tmp/nav-test-oct.log`, guest console
`/tmp/nac-visible-av9ggkct/console.log`.

| Marker (console.log line) | Value |
|---|---|
| `:531` | `NAC_MENU_NAV_NOT_GUI_THREAD` once — proves the `sendPostedEvents` fallback is a worker-thread hook and could never deliver idle clicks alone |
| `:549` | `NAC_MENU_NAV_REQUEST tile=0 seq=1 px=372 py=120` |
| `:554` | **`NAC_MENU_NAV_WAKE seq=1 window=0x12b6a30 via=requestUpdate n=1`** (the fix) |
| `:555` | `NAC_MENU_NAV_DELIVER seq=1 tile=0 ... age_ms=538` (GUI thread) |
| `:566` | `NAC_MENU_NAV_RESULT seq=1 tile=0 ok=1 application_changed=0` |
| `:587-600` | seq=3 tile=1 delivered, `applicationChanged count=1/2` |
| `:617-633` | seq=4 tile=1 after the payload round-trip, `applicationChanged count=3` |
| — | **0** occurrences of `NAC_RT_HMI_EXIT=139` (grep count 0) |

The witness summary: `requests=4 deliver=4 ok=4 failed=0 stale=0
nav_fail=0 tiles=0,1,2 applicationChanged 0->3 timer_evidence=True`; every check
`ok`; `NAC_QT_TIMER_START`, `NAC_QT_SIGNAL4/5 index=1/2` and
`NAC_HMI_TRACE activate tile=N class=IconLabelButton_QMLTYPE_21` prove the stock
focus/activate/QTimer/clicked chain ran. The payload page still opens from the
bottom-left tile, `NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0`, BACK
returns, and navigation works again afterwards.

Note (limit 4): `NAC_MENU_NAV_POS ... sane=0` appears for some tiles — the
`QQuickItem` offset-to-window read is unverified and yields garbage there. The
driver treats `sane=0` as *unknown* and does not filter, so it neither blocks
navigation nor activates a provably hidden tile; this is exactly as documented
and the run passed.

If a future run reports `NAV_NOT_SHOWN` with `sane=1`, see limit 4; if it
reports `NAV_NO_ACTIVATE`, the interface's `activateCurrentFocusItem` path
differs from the disassembly and the `BaseButton::activate(item)` fallback
(already implemented) should be forced.

## 11. WHD shell witness (`run-shell-test.sh`)

**Status: created statically, not run yet.** The bridge's opt-in WHD shell mode
(`NAC_RT_WHDSHELL=1`, set by `run-carousel.sh`) is being integrated
concurrently; this witness is the automated proof for it and will be run once
that build is in place. Nothing in this section is a runtime claim.

```sh
./run-shell-test.sh                            # WHD 1920x720 (default), ~10-20 min TCG
NAC_WITNESS_APP_WAIT=45 ./run-shell-test.sh    # slower host: longer per-click wait
```

`run-shell-test.sh` sets the interactive HMI env (`TRACE_HMI`,
`PEUGEOT_WELCOME`, `CAROUSEL_TEST`, `CAROUSEL_KEEP_OPEN`, `SUPPRESS_ONOFF`,
`PAYLOAD_MENU=1`, `NAVIGATE=1`, `WHDSHELL=1`, `W=1920 H=720`) and runs
`tools/shell_witness.py`, which wraps `run_visible_emu` (real AppKit viewer,
real guest) exactly like the nav/menu/WHD witnesses.

What it proves (the console markers it requires):

1. **WHD composite frame** — `NAC_RT_WHDSHELL=1 frame=1920x720
   content=1280x720 origin=320,0 …` plus
   `NAC_HMI_TRACE carousel_capture_window`; the received frame is 1920x720 and
   both sampled 320 px strips are non-black (left `x<320`, right `x>=1600`, the
   emulator-rendered sidebars). A strip that stays entirely black fails.
2. **Five in-guest pages** — clicks on the music / phone / navigation /
   applications / vehicle tiles must each log
   `NAC_MENU_APP id=<id> open=1 page=<n>` with `page` = tile index
   (0,1,2,3,5), change the frame (pixel diff > 0) to a painted page, log
   `NAC_MENU_APP_BACK id=<id>` when its BACK button is clicked, and return to
   the composited carousel frame before the next tile.
3. **Payload page unchanged** — the bottom-left Climate tile still logs
   `NAC_MENU_OPEN`; payload row 1 still logs
   `NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0`; BACK still logs
   `NAC_MENU_BACK`.
4. **No crash** — no `NAC_RT_HMI_EXIT`, no `NAC_RT_CRASH`.

PASS prints `SHELL WITNESS PASS` and exits 0; FAIL prints
`SHELL WITNESS FAIL: <reason>` and exits 1. Per-click wait is 30 s
(`NAC_WITNESS_APP_WAIT`), overall deadline 900 s.

Geometry: clicks stay authored in the SD 800x480 layout (like every other
witness) and are mapped onto the factory content rectangle of the live frame:

```
x = content_x0 + sx * content_w / 800     # WHD: 320 + sx*1280/800
y = content_y0 + sy * content_h / 480     # WHD: sy*720/480
```

At SD 800x480 this is the identity (the content is the whole frame), but the
shell composite itself is WHD-only — at 800x480 the bridge has no sidebars and
does not print the shell layout marker, so the witness requires 1920x720. With
the rule above the usual SD coordinates work unchanged: tile centres music
(155,80)->(568,120), phone (645,80)->(1352,120), navigation
(155,240)->(568,360), applications (645,240)->(1352,360), vehicle
(645,400)->(1352,600), climate (155,400)->(568,600); page BACK is the usual
(740,30)->(1504,45) and payload row 1 (155,95)->(568,142).

Evidence: `/tmp/nac-shell-{carousel,music,phone,navigation,applications,
vehicle,payload,back}.ppm` (1920x720) plus `/tmp/nac-shell-live.ppm` (viewer
snapshot) and the run's `console.log`. The witness memoises its per-frame pixel
scans (non-black count, sampled strip counts, pairwise diffs keyed by the Frame
object) so waiting does not starve the TCP poll under TCG, like the other
witnesses.

Static status (2026-11-23, no QEMU): `python3 -m py_compile tools/shell_witness.py`
and `sh -n run-shell-test.sh` pass, and a synthetic fake-guest harness exercised
the full witness state machine — the PASS path (ordering, exact click
coordinates, evidence names) plus FAIL paths for a missing `NAC_MENU_APP`
marker, a missing `NAC_MENU_APP_BACK`, an HMI crash marker, a black sidebar
strip, a wrong page index and a missing `NAC_RT_WHDSHELL` marker. The witness
itself has **not** been run against the emulator yet.
