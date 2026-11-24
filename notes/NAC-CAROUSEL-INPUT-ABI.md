# NAC factory-carousel mouse input — complete technical record

> For the current state of the whole project, read **`HANDOFF.md`** first. This
> file is the reverse-engineering record (addresses/ABI) and remains valid; the
> later interactive `SETTINGS / PATCHES & PAYLOADS` work is documented in
> `notes/PAYLOAD-MENU-EMU.md`.

Date: 2026-11-22 (session that closed the carousel input task). Target: NAC Wave 4
`44.07.33.32_NAC-r0` HMI under QEMU sabrelite TCG (diagnostic initramfs/chroot).
Companion to `notes/REALTIME-EMU.md` (usage/runner view) — this file is the
reverse-engineering record: exact addresses, Qt/ARM ABI facts, the stock input
architecture, the interposition rules (including one that actively broke the
stock chain), and the evidence index. Everything below was verified on this
exact firmware unless marked otherwise.

## 1. Final result (what is proven)

`./run-carousel-test.sh` prints `WITNESS PASS` reproducibly (final artifact,
exit 0). One host mouse click into the AppKit viewer:

```
NACI move/press/release → delivered on the Qt GUI thread into the real factory
carousel window (via=carousel, vis=1 exp=1)  → stock focus/activation:
BaseScreen::setFocusIndex(tile) + BaseButton::activate() → setPressed(true)
[pressed=1 probe, pressedChanged(6) emitted] → the button's OWN ~50ms activation
QTimer fires [timeout signal observed] → BaseButton::onActivationTimeout() →
released(1) + clicked(2) signals emitted → the QML onClicked handler runs →
carouselHandler.applicationChanged(...) → its genuine body logs its debug
literal ("applicationChanged native body reached") → master-client app-switch
vtable call.
```

Every link is stock firmware code. The bridge (LD_PRELOAD `libNacStreamBridge.so`)
only: queues input, delivers it on the GUI thread, validates the target window,
and triggers the exported stock activation API after delivering the click.
No slot is called directly; nothing in `firmware/` or `repos/` is modified
(all diagnostics are guest-overlay, opt-in env-gated).

## 2. The original crash — root cause (with addresses)

Crash (pre-fix, `/tmp/nac-visible-d08dkjn2/console.log:497-504`): SIGSEGV inside
`QWindowSystemInterface::handleMouseEvent` →
`QtSharedPointer::ExternalRefCountData::getAndRef(QObject const*)+0x8`.

- libQt5Gui 5.5.0 (this rootfs): 7-arg `handleMouseEvent(QWindow*, ulong,
  QPointF const&, QPointF const&, QFlags<MouseButton>, QFlags<KeyboardModifier>,
  MouseEventSource)` @ `0x3661cd24`; the 6-arg overload @ `0x3661ce00`.
- Disassembly at `0x3661cd80`: `bl getAndRef(r0=window)` **before** the event is
  queued — the passed `QWindow*` is dereferenced immediately on the caller's
  thread. A null window is safe (beq branch); a freed non-null window faults.
- The old bridge called `handleMouseEvent` from a background socket thread using
  the attach-time cached `hmi_carousel_window`. The stock state machine destroys
  that window a few seconds after the menu opens (see §6), so the cached pointer
  went stale → `getAndRef` on freed memory. (The two `libHMIUtils` frames above
  the restorer are the firmware's own SIGSEGV backtracer:
  `uifwk::utils::installBacktracer` @ `0x37552e54`, frames `+0x78`/`+0x78`.)

Fix (`emulator-rt/guest-src/nac_stream_bridge.c`):
1. The socket thread only parses NACI packets and enqueues them into a
   spinlocked 64-slot ring (moves are droppable; a full ring drops the oldest
   slot for state-changing events).
2. Delivery runs **on the Qt GUI thread** inside `eglSwapBuffers`
   (`QSG_RENDER_LOOP=basic` renders on the GUI thread — every swap is a
   GUI-thread moment).
3. The cached carousel window is validated against
   `QGuiApplication::topLevelWindows()` before every use — see the QList ABI
   below. List entries are only compared **by address** (never dereferenced),
   so a layout misread can only produce a false negative, never a crash.
4. On a stale window the event is dropped with
   `NAC_RT_INJECT_STALE`/`NAC_RT_INJECT_NO_WINDOW` logs; focusWindow() is the
   fallback. Zero crashes across the whole matrix including dead-window clicks.

## 3. Qt 5.5 ARM32 ABI facts (empirically pinned on this firmware)

- **QList iteration** — from this build's own disassembled
  `_ZN15QGuiApplication15topLevelWindowsEv` @ `0x36630dec`: the returned QList
  object is one `Data*`; the element index range is `begin = *(int*)(Data+8)`,
  `end = *(int*)(Data+12)` (element units), and the element array is at
  `Data+16`. (My first guess of `{ref,size,alloc,start}` at +4/+12 was wrong;
  the dump showed garbage entries — the disassembly was the ground truth.)
- **QEvent layout**: vptr@0, `QEventPrivate*`@4, **type int@8** — calibrated
  by hooking the 7-arg QMouseEvent ctor (type argument in r1) and reading the
  object back (`w2` low bits == type). Mouse types: press=2, release=3, move=5.
- **QMetaObject::activate overloads in libQt5Core 5.5.0**: 4-arg
  `(QObject*, const QMetaObject*, int, void**)` @ `0x35ebb2e4`; 3-arg
  `(QObject*, int, void**)` @ `0x35ebb314`; 5-arg `(QObject*, int, int,
  void**)` @ `0x35eba64c`. Moc signal bodies use the 4-arg form; hooking all
  three gives complete signal visibility.
- **QGuiApplicationPrivate::processMouseEvent** @ `0x36635070` is a **static**
  member (mangles identically to an instance method — takes just the queued
  MouseEvent record in r0). It is the queue drain: hooking it proves the
  injected events entered processing.
- **The 7-arg QMouseEvent ctor** `(Type, QPointF const& local, QPointF const&
  global, QPointF const& windowPos, Qt::MouseButton, QFlags, QFlags)` is the one
  the queue processing uses (ARM32: sret r0, type r1, three QPointF* by ref).
- **Delivery functions** (all exported, PLT-reachable, hookable):
  `QQuickWindowPrivate::deliverMouseEvent` @ `0x36ec1af4` and
  `QQuickWindowPrivate::deliverInitialMousePressEvent` @ `0x36ec18ec`
  (Qt 5.5 `qquickwindow.cpp`, fetched from qtdeclarative v5.5.0: clip-prune →
  reverse paint-order child walk (visible/enabled/culled guards) → item's own
  `acceptedMouseButtons & button` + `contains()` → cloneMouseEvent + grabMouse
  + `q->sendEvent(item, clone)`). With no grabber, moves/releases are dropped;
  only presses get the item walk.
- **Unresolved**: my hook on `QQuickWindow::sendEvent` @ `0x36ec12c8` never
  fired even while the walk demonstrably delivered (its callers are inside
  libQt5Quick), while the deliver* hooks in the same library did fire. Not
  needed for the final chain; left as an open question.

## 4. How the vehicle actually routes input (the key discovery)

The compiled QML `Screen` types (e.g. the carousel root
`MenuPopup_GeneralMenuLogic_QMLTYPE_27`) **consume raw window-level mouse
events by design**: in the item walk, the screen root itself accepts the press
(`accepted=1` logged by the `deliverInitialMousePressEvent` hook) and the events
never reach the tile items below. The UiKit plugin's own doc string states it:
*"A fullscreen MouseArea prevents any corresponding signals from reaching
through the Screen."* In the vehicle, touch reaches the HMI through the
**winston gesture layer → InputEvents service command channel**, never through
QML mouse events:

- `CCarouselHandler::registerInputCommands` @ `0x3790dc8c` registers
  `"HMI_2115_MenuPopup_GeneralMenu"` command lines via
  `HMIMasterClientLib::sltRegisterInputCommand` (`InputEvents::SInputLine`
  descriptors), and commands arrive in
  `CCarouselHandler::sltInputCommandReceived(SOutputLine, SExtraParam)`.

Because that gesture service does not exist under QEMU, the delivered click is
completed through the **stock non-touch activation channel** (the vehicle's
rotary-knob path), triggered from the GUI thread after the mouse events are
delivered: `BaseScreen::setFocusIndex(tile)` + `BaseButton::activate()`. This
is the same code a knob press runs in the car.

## 5. The stock activation chain (uikit plugin, all disassembled)

Plugin: `/usr/lib/qt5/qml/UiKit/libdeclarative_uikitplugin.so.1.0.0`
(decompiles in `decomp/uikit_declarative.c`, Ghidra headless).

- `BaseButton` ctor: activation **QTimer embedded at `this+0x70`** (parent 0,
  GUI thread), interval from the button (`this+0x8c = 0x32` → ~50 ms; the
  `remainingTime()` probe read 43–52 ms), connected
  `timeout → onActivationTimeout` via QSlotObject. Also connects
  `QQuickItem::visibleChanged → fakeRelease` and `enabledChanged → fakeRelease`
  (so hiding a pressed button auto-releases).
- `BaseButton::activate()` @ `0x23944`: `QTimer::start(this+0x70)` →
  `setPressed(this,true)` → emit `pressed(...)` →
  `ProjectConfigurationInterface::instance()->vtable+0x3c(this+0x20)`.
- `BaseButton::setPressed(bool)` @ `0x32838`: **guard — early return unless the
  value changes** (`this[0x2c] == param_1`); then writes the flag, debug-logs,
  emits `pressedChanged` (moc index 6).
- `BaseButton::onActivationTimeout()` @ `0x22bcc`: straight-line (no guard):
  `QTimer::stop` → `setPressed(false)` → emit `released(...)` (moc 1) → debug
  log → emit `clicked(...)` (moc 2). **The button's own QTimer drives this.**
- `BaseButton::fakeRelease()` @ `0x34370`: stops timers, guard
  (enabled && pressed && visible), `setPressed(false)`, emits `released` —
  note it does **not** emit `clicked` (clicked comes from `mouseReleaseEvent`
  and `onActivationTimeout`).
- `BaseScreen::setFocusIndex(int)` @ `0x284ec`: guard
  `0 <= index < focusableItemsCount()`, stores at `this+0x20`, sets Qt focus on
  the item. `focusableItem(int)` @ `0x27ddc`, `focusableItemsCount()` @
  `0x27d14` exported.
- `BaseScreen::activateCurrentFocusItem()` @ `0x27eb0`: item =
  `focusableItem(this, *(this+0x20))` → `QMetaObject::cast` to BaseButton →
  `BaseButton::activate()` @ `0x282f8`.
- **Moc signal index table** (from the moc string table at plugin file offset
  `0x6023c`): 0=pressed, 1=released, 2=clicked, 3=longPressed,
  4=maintainedPress, 5=textChanged, 6=pressedChanged, 7=checkableChanged,
  8=checkedChanged, 9=pressSoundIdChanged, 10=releaseSoundIdChanged,
  11=longPressSoundIdChanged, 12=checkSoundIdChanged, 13=uncheckSoundIdChanged,
  14=maskSourceChanged, 15=alphaThreshholdChanged, 16=longPressEnabledChanged,
  17=longPressRepeatEnabledChanged, 18=preventStealingChanged,
  19=longPressIntervalChanged. (QML bindings on the tile react to `pressed`
  and re-write properties → the 11/15/16 cascade observed after the timer.)

## 6. `CCarouselHandler::applicationChanged(int)` — the native witness

libHMIInternalApplication.so.1.0.0 (decompile: `decomp/HMIInternalApplication.c`).

- Body @ `0x3790d860`. First logs the literal
  `"void CCarouselHandler::applicationChanged(int)"` — link-time vaddr
  **`0x37937230`**. **This HMI maps its libs at link addresses (no ASLR)** —
  `dlsym(applicationChanged) == 0x3790d860` exactly, so the literal sits at
  `0x37937230` at runtime.
- The witness hook: interpose `_ZN7QString15fromUtf8_helperEPKci`
  (libQt5Core, PLT-imported by libHMIInternalApplication) and match
  `str == 0x37937230`. **Anchor the bias on a symbol we do NOT interpose**
  (`applicationChanged` itself) — anchoring on `openCarousel` (which we hook)
  would return our own pass-through address. Cache the env test and the real
  function pointer; fromUtf8 is hot at QML load time.
- `switch(param_1)`: 0→(0x10000,0), 1→(0x10100,0x100), 2→(0x10200,0x200),
  3→(0x10300,0x300), 4→(0x10400,0x400), 5→(0x10500,0x500), 6→(0x19300,0x9300)
  — then two calls through `vtable+0x34` on `*(this+0x30)`
  (HMIMasterClientLib): the real in-vehicle app-switch.
- `CCarouselHandler` is embedded at `CHMIInternalApplicationMain + 0x15c`
  (version-specific; verified via the stock `onEnterUserOnState` call).

## 7. Interposition rules on this firmware (learned the hard way)

- **Cross-library PLT calls are hookable** (preload first in global scope):
  everything in libQt5Core/libQt5Gui/libQt5Quick reached via PLT — egl hooks,
  `processMouseEvent`, `QMouseEvent` ctor, `deliverMouseEvent`,
  `deliverInitialMousePressEvent`, `QMetaObject::activate`, `QTimer::start`,
  `QString::fromUtf8_helper` — all fire reliably.
- **The QML engine dlopens the UiKit plugin into the LOCAL scope.**
  Consequences:
  1. `dlsym(RTLD_DEFAULT, …)` cannot find its symbols. Resolve them via
     `dlopen("/usr/lib/qt5/qml/UiKit/libdeclarative_uikitplugin.so.1.0.0",
     RTLD_LAZY|RTLD_NOLOAD)` (returns the already-loaded mapping).
  2. **Never interpose the plugin's own members (BaseButton::setPressed/
     released/clicked) with `dlsym(RTLD_NEXT, …)` pass-throughs.** RTLD_NEXT
     cannot see the local-scope lib → `real == NULL` → the hook silently
     **swallows the call**. This exact mistake made the entire stock
     press/click chain look dead for many iterations (symptom:
     `activate()` left `pressed=0`; the timer fired but nothing emitted).
     The fix was removing those hooks; the genuine chain then worked
     perfectly. Diagnostic rule: if a pass-through hook never logs AND the
     behavior it wraps is missing, check `real != NULL` before assuming the
     firmware is at fault.
- Read-only calls into local-scope libs (isPressed, focusableItem,
  focusableItemsCount, setFocusIndex, activate, onActivationTimeout) work fine
  through the RTLD_NOLOAD handle on the GUI thread.

## 8. Window lifetime & zone behavior (verified)

- The stock state machine **hides the carousel ~5 s after open**
  (`ZoneManager::hideInternalPriv` on the carousel item; logged via the hook).
  Without mitigation the window is destroyed shortly after; clicks that land
  on the dead window are dropped safely (stale/NO_WINDOW).
- `NAC_RT_CAROUSEL_KEEP_OPEN=1` (opt-in) denies the hide for the captured
  carousel item only — the diagnostic hold that keeps the menu up for input
  testing.
- The state machine also raises `ONOFF_0017_ModuleIsCharging.qml` as a
  full-screen zone-0 popup over the menu, because the power/charging services
  are absent under QEMU (in the car this popup is not up during normal menu
  use). `NAC_RT_SUPPRESS_ONOFF=1` (opt-in) skips that requestShow. Both are
  guest-overlay diagnostics, no firmware change.
- The carousel window is transient even so: the reliable click moment is the
  first streamed frame after activation; the witness clicks immediately
  (`NAC_WITNESS_CLICK_DELAY`, default 1.5 s).

## 9. Genuine Pixel-universe asset staging

- Source: `firmware/.../Firmware/AUTO/Universes/ui-pixel-wvga.tar.gz` —
  `trameAbiance_MenuGeneral.png` and many `ambiance_*/` members are **tar
  hardlinks** to `ambiance_1/common_util/FOND_Utilitaires.png`.
- `tools/prepare_rt.py` extracts exactly 19 members as regular files (the
  hardlink target bytes; the archive is never touched): FOND_Utilitaires.png +
  `PP_secondary/COMMON_{Media,Nav,Climate,Settings,Phone,Apps,Drive,
  androidAuto,carplay}{,_click}.png`.
- `emulator-rt/guest/rt-start.sh` (opt-in `NAC_RT_CAROUSEL_TEST=1`) stages
  them into BOTH candidate paths: the canonical universe
  `/media/datastore/ui/HMIResources/Universes/Pixel/assets/images/
  ambiance_1/{common_util,PP_secondary}/` (+ a `trameAbiance_MenuGeneral.png`
  copy) and the QML-relative
  `.../HMIInternalApplication/qml/PP_secondary/` (each icon as `.png` and
  extensionless, since `iconSource` has no extension). Marker:
  `NAC_RT_PIXEL_AMBIANCE_STAGED=18`.
- Observed effect: the streamed carousel frame changes 68,492 px after a
  delivered click — the clicked Media tile fills with the real Pixel styling
  `(0,28,45)` + label text (0/12400 → 12400/12400 nonblack in the tile rect);
  zero-delivery control runs change 0 px. Whether the per-tile **icon art**
  resolves through the `image://ambiance/` provider is still unverified — the
  pressed-state background is what the evidence shows.

## 10. Tile geometry & click mapping (SD 800×480)

`MenuPopup_GeneralMenuLogic.qml`: left column x 0..310 — Media y 0..160,
Nav 160..320, Settings 320..480; right column x 490..800 — Phone y 0..160,
Apps/Internet 160..320, Drive 320..480. `focusableItems` order =
[Media, Phone, Nav, Internet, Settings, Drive]. Tile centers used by the
witness: Media (155,80) → focus index 0, Drive (645,400) → 5, Phone (645,80) → 1.
Each tile's `onClicked: carouselHandler.applicationChanged(EnumQML.INFO_FMUX_*)`.

## 11. Tooling & env (as shipped)

- `run-carousel.sh` — interactive: real firmware HMI, live mouse-as-touch in
  the native AppKit viewer. `run-carousel-test.sh` — the automated witness
  (clicks 3 tiles, prints PASS/FAIL, saves PPM evidence + ScreenCaptureKit
  capture of the real macOS window).
- `tools/rt_click_witness.py` wraps `run_visible_emu` (spies the qemu run dir
  via the Popen `--run-dir` argument) and drives `ViewerServer.queue_input`
  from the viewer loop thread. PASS requires: ≥1 press + ≥1 release with
  `via=carousel`, the native `applicationChanged` witness line, and no HMI
  crash/bridge crash-reporter line.
- Env (all opt-in diagnostics, guest-side only): `NAC_RT_TRACE_HMI=1`,
  `NAC_RT_PEUGEOT_WELCOME=1`, `NAC_RT_CAROUSEL_TEST=1`,
  `NAC_RT_CAROUSEL_KEEP_OPEN=1`, `NAC_RT_SUPPRESS_ONOFF=1`;
  `NAC_WITNESS_CLICK_DELAY` (host-side witness timing); `NAC_RT_NO_INPUT=1`
  disables the input thread. Sizes/probe: `NAC_RT_W/H/PORT/SWAPS/PROBE`.
- The QML engine's local-scope dlopen means **guest Qt plugin paths in hooks
  must use the RTLD_NOLOAD handle**, not RTLD_DEFAULT/RTLD_NEXT (§7).
- ScreenCaptureKit capture tool: `tools/capture/capture_nac_window.swift`
  (compiled to `/tmp/nac-capture-carousel`; matches the window by title
  "NAC real-time emulation" owned by "NAC Viewer"). It is transiently flaky
  (rc=1 seen once); re-run if that happens.

## 12. Evidence index (this session's key runs)

- Crash run (pre-fix): `/tmp/nac-visible-d08dkjn2/console.log:497-504`.
- Genuine-chain first PASS (direct completion OFF, hooks removed):
  `/tmp/nac-visible-lt6lwd0t/console.log:485-520` — before_activate=0 →
  TIMER_START → after_activate=1 → timer remaining=0 → timeout(0) →
  pressedChanged(6) → released(1) → clicked(2) → "applicationChanged native
  body reached". `WITNESS PASS`, exit 0.
- Final clean-artifact PASS: `/tmp/nac-visible-98gq1arm/console.log:488-523`
  (same signal ladder + macOS capture rc=0).
- Delivery-chain proof run (all Qt layers): `/tmp/nac-visible-4w8qqxhp`
  (INJECT → PROCESS_MOUSE → MOUSE_EVENT(type/local) → QML_DELIVER →
  INITIAL_PRESS accepted by the compiled Screen root).
- Timer/press diagnostics that exposed the swallowed calls:
  `/tmp/nac-visible-ajkidrt3` (after_activate=0 with the broken hooks) vs
  `/tmp/nac-visible-lt6lwd0t` (after_activate=1 without them).
- Frames: `/tmp/nac-carousel-{before,press,after,live}.ppm` (+ `.png` copies);
  macOS window captures: `/tmp/nac-carousel-macos-window.png`,
  `/tmp/nac-carousel-appkit-final.png` (1600×1074, ~42 % nonblack with the
  dark-blue tile styling present — the AppKit window itself, not just RGB).
- Ghidra decompiles: `decomp/HMIInternalApplication.c`,
  `decomp/uikit_declarative.c`, `decomp/uikit_platform.c`,
  `decomp/UniversePixel.c` (+ earlier `decomp/zonelib.c` for the zone
  manager). Rebuild with `tools/ghidra_decomp.sh`-style headless runs
  (Ghidra 12.2 at `tools/ghidra/ghidra_12.2_PUBLIC`, JDK at `tools/jdk25`).

## 13. Files changed in this session

- `emulator-rt/guest-src/nac_stream_bridge.c` — queued input, GUI-thread
  delivery, topLevelWindows validation, stock activation driver, timer probes.
- `emulator-rt/guest-src/nac_hmi_trace.h` — all trace/witness hooks (screen
  registry/attach, fromUtf8 literal witness, QMetaObject::activate overloads,
  QTimer::start, processMouseEvent, QMouseEvent ctor, deliver* functions,
  hide logging/denial, ONOFF suppression).
- `emulator-rt/guest/rt-start.sh` + `tools/prepare_rt.py` — Pixel asset
  staging (19 files, hardlink-safe).
- `tools/qemu_rt3.py` — env pass-through additions.
- `tools/rt_click_witness.py` (new), `tools/capture/capture_nac_window.swift`
  (new), `run-carousel.sh` + `run-carousel-test.sh` (new one-command launches).
- `notes/REALTIME-EMU.md` — usage-level story and honest limitations.

## 14. Honest limitations (unchanged from the task brief)

1. This is the factory HMI inside the **diagnostic initramfs/chroot**, not a
   stock-systemd boot; the stock boot path remains incomplete
   (missing early-init.sh, persistence, D-Bus provisioning, /dev/galcore,
   stock compositor — see REALTIME-EMU.md "Stock boot versus the stock
   display").
2. The raw window mouse press/release is consumed by the stock `BaseScreen`
   input gate exactly as a compositor event would be in the car; the tile
   *selection* completes through the stock knob-equivalent activation API
   because the vehicle's `winston → InputEvents` gesture service does not
   exist in QEMU.
3. `applicationChanged`'s master-client app-switch was invoked; the downstream
   master→HMI screen switch was not observed in the captured window (the
   master is the partially provisioned diagnostic one).
4. Tile icon art through the `image://ambiance/` provider unverified (§9).
5. Version-specific offsets (`CCarouselHandler` at +0x15c, literal vaddr,
   signal index table) are pinned to 44.07.33.32 and must be re-derived for
   any other firmware.

## 15. Open follow-ups (if this is picked up again)

- **The true in-vehicle touch path**: simulate the `InputEvents` command
  channel (the winston gesture layer's output). Hook points:
  `HMIMasterClientLib::sltRegisterInputCommand`,
  `CCarouselHandler::sltInputCommandReceived(SOutputLine, SExtraParam)` —
  registering the command lines and synthesizing a command would let raw
  delivered touch drive tiles without the knob-API trigger, closing the last
  fidelity gap.
- Make the **master→HMI app-switch visible** (stub more services so the
  master actually switches the screen after `applicationChanged`).
- Resolve the `QQuickWindow::sendEvent` interposition asymmetry (§3) if
  item-level mouse visibility is needed.
- Verify the ambiance image provider path for tile **icon art** (§9).
- Faster boots: the ~2.5-min witness cycle is TCG-bound; a snapshot-based
  fast-resume would speed future iterations.
