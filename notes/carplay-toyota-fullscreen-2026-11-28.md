# CarPlay windowed/fullscreen (Toyota-style) and resolution/scale profiles on NAC

**Date:** 2026-11-28 · **Status:** web research + static RE, no code change, no QEMU, no vehicle test
**Scope:** (a) is the Toyota 2022+ "CarPlay in a window + expand button" a Toyota hack or
native CarPlay; (b) can the same be done on a Peugeot NAC Wave 4; (c) how CarPlay chooses
resolution/UI scale, and which display profiles are worth trying on a 1920×720 NAC panel.
**Inputs:** public sources cited in §9 (all fetched 2026-11-28) and our own decompilation in
`decomp/libCarPlayAL.c`, `decomp/libcarplayapi.c`, `decomp/libCarPlayAppFwkService.c`.
**Honesty:** `vehicle_tested=false`, `installable=false`. No iPhone and no NAC were involved.
NAC statements are static RE or inference and are labelled as such.

**Claim labels**

- **Fact** — stated by a cited source, or read directly out of the shipped binaries/decomp.
- **Inference** — follows from facts, not directly demonstrated.
- **Unproven** — plausible, no end-to-end evidence (especially anything "on a NAC").

---

## 0. Bottom line

1. **The expand button is Apple's, not Toyota's.** CarPlay has had a native
   **"Always Available" resize button** since iOS 13: if the head unit declares **two or more
   view areas** for a display, CarPlay draws a resize control *inside its own UI* that asks the
   phone to re-render at another declared view area. WWDC19 §"dynamic screen resizing" describes
   exactly the Toyota behaviour, including the reason for it ("show CarPlay in a full-screen
   configuration without reserving space in the native UI for dedicated control to exit").
   **Fact** (WWDC19, June 2019).
2. **The Toyota sidebar itself is Toyota HMI chrome.** The car composites its own column next to
   the H.264 video and declares the remaining rectangle as the CarPlay view area. The expand
   glyph, however, is drawn by iOS inside the video area, in CarPlay's status bar — which is why
   owners see it "above the clock" and why it survives Toyota UI restyling. **Fact** for the
   mechanism (WWDC19/WWDC23); **inference** for the exact Toyota rectangle split.
3. **So the answer to "native or Toyota modification?" is "both, at different layers":** native
   CarPlay feature (multiple view areas + always-available resize button + transition timing),
   enabled and shaped by OEM configuration. It is not a Toyota hack and not something Toyota
   could have invented without Apple. **Fact** for the feature's existence; **inference** that
   Toyota uses precisely it (strong: same glyph, same place, same behaviour, same era, and Ford
   ships the identical control).
4. **NAC: fullscreen-by-config is plausible; Toyota-style windowed+expand is not.** The shipped
   Continental/Cinemo stack declares **one** CarPlay display rectangle (`CE_CONF_DisplayProps` =
   6 integers + one UUID string, no view-area/safe-area fields) and contains **no**
   `viewArea`/`safeArea`/`initialViewArea`/`displayPanels` vocabulary at all. Multiple view
   areas need the CarPlay Communication plug-in **R15 or newer** (iOS 13+ APIs). Without it,
   changing the CarPlay size means **ending and restarting the CarPlay session** with different
   display properties — no in-session expand button, no animation. **Fact** for the static
   contents; **inference** for the R15 requirement being the blocker.
5. **NAC has a second, cheaper lever: it already lies about the panel.** For the 1920-wide
   screen types (4/5, "DS") the shipped AL rewrites the declared CarPlay **pixel width to 1200**
   (`0x4b0`) and pairs it with 153×87…183×109 mm. That is a 1200×720-ish window with a
   low-density panel — i.e. exactly "small window, large UI". Changing those numbers is a
   config/constant change, not a new protocol. Whether it survives validation and looks right is
   **unproven** until run. **Fact** for the code path; **inference** for the visual consequence.

---

## 1. What Toyota actually does

### 1.1 Timeline (all owner-reported)

| When | What | Source |
|---|---|---|
| 2022-04 | 2020–2022 Highlander 12.3" cannot do fullscreen CarPlay; 1/3 of the screen is reserved | ToyotaNation thread, 2022-04-04 |
| 2023 MY | New "Toyota Audio Multimedia" HU (different OS, not Entune) does fullscreen CarPlay; older cars do not get it | ToyotaNation replies, 2022-11-29 |
| 2024-07 | Tundra OTA **2170** adds the Toyota sidebar *and* a "double arrow" that removes it | Tundras.com, 2024-07-23/24 |
| 2024-08 | Land Cruiser owners: "expansion arrow top left to make CarPlay full screen" | LandCruiserForum, 2024-08-17 |
| 2025-01 | 2024 LC on HU **1810** has no sidebar; 2025 Camry/LC on **2036** has it. Dealer cannot upgrade 1810 | LandCruiserForum, 2025-01-02…05-29 |
| 2025-04 | Tundra + Corolla Cross: CarPlay starts with the Toyota side menu; "inside CarPlay above the clock, there is now a button to go fullscreen" | r/CarPlay, 2025-04-26 |
| 2025-05 | Lexus gets the same via an update ("similar to Toyota") | r/CarPlay comment, 2025-04-27 |

Two distinct user-visible things shipped together:

1. **Sidebar**: Toyota's own column (recent Toyota apps + clock/signal) shown next to CarPlay.
2. **Expand control**: a double-chevron in the CarPlay status bar, top-left, adjacent to
   CarPlay's clock; tapping it makes CarPlay take the full panel and hides the sidebar.

### 1.2 Who draws the expand glyph

Owner descriptions put it "above the clock / cell signal icons in CarPlay" and "just below the
clock in the top left". In CarPlay the clock is part of **CarPlay's status bar**, i.e. inside the
phone-rendered video. The WWDC19 feature is explicitly "a button **within the CarPlay UI**", and
Ford's implementation is described identically by owners ("the arrows just below the clock in the
top left of the screen is the full screen button", Bronco6G 2025-08-28). Conclusion: **the glyph
is iOS-drawn, inside the video area, positioned by CarPlay's status-bar layout; Toyota only
declares the two layouts and animates its own chrome.** **Fact** (WWDC19) + **inference**
(identification with Toyota's glyph).

### 1.3 How you get back to Toyota UI

Owners describe three routes, and they are three different mechanisms:

- **Hardware `MENU` button** on the Toyota head unit — always works, HMI-level, no CarPlay
  involvement. **Fact** (Toyota manuals describe MENU as the system-menu key; owner posts).
- **A "Toyota" app tile inside CarPlay's app grid** — tapping it returns to the native UI. This
  is Apple's OEM-icon/app mechanism: the `/info` dictionary has `OEMIcon`, `OEMIcons`,
  `OEMLabel`, `OEMIconVisible` keys, and automaker apps can be surfaced in CarPlay. That an OEM
  app can also *switch the head unit's source* is **inference** from behaviour; the exact
  message is not public. (Mazda CX-90 does the same thing — "a Mazda tile appears", owner report
  2025-05.) **Fact** that OEM icons exist in `/info`; **unproven** which channel performs the
  source switch.
- **The expand control again** to re-show the sidebar (toggle).

There is no evidence of a floating Toyota overlay button drawn on top of CarPlay video.

---

## 2. Apple's display model (public sources)

Apple's CarPlay display model has three public layers. All of this is from WWDC sessions that
are still online; the underlying protocol is under MFi NDA, so exact key names below iOS 13 are
partly from reverse engineering (§9).

### 2.1 Before iOS 13

"The vehicle declares the physical size and resolution of the display and iPhone will setup an
H.264 video stream of that size which will be rendered to the display." One display, one
rectangle, **fixed for the life of the session**. **Fact** (WWDC19).

### 2.2 iOS 13 / CarPlay Communication plug-in R15 — view areas + dynamic resizing

- A **view area** is "the rectangle that CarPlay can draw a user interface image into".
- A **safe area** is a rectangle inside it that is guaranteed visible/interactive (used for
  trim, round corners, virtual gauges). CarPlay keeps buttons/lists/status info inside the safe
  area; outside it the pixels are black.
- **Multiple view areas per display** are allowed. "The size of the CarPlay UI can change on the
  fly at the user's request by declaring multiple view areas… ideal for systems that support
  configurable horizontal split screens… CarPlay can provide an **Always Available button** for
  the user to trigger a resize request **from within the CarPlay UI**."
- The vehicle declares **transition duration**, and during the transition "CarPlay is telling the
  native system the size of the encoded image in the H.264 frame, allowing the vehicle system to
  synchronize the position of its own UI elements." Resize can also be triggered from native UI.
- **Requires "new APIs available in the CarPlay Communication plug-in R15"** (iOS 13, 2019).
  **Fact** (WWDC19 session 252).

### 2.3 iOS 17/18 (WWDC23) — windowed CarPlay polish

- "Your built-in vehicle UI may have additional layouts where CarPlay appears alongside widgets
  or other elements. In this case, **support dynamic screen resizing** so people can seamlessly
  switch between layouts."
- If a widget sits next to CarPlay, CarPlay **insets itself automatically**; the car should give
  it as much space as possible rather than pre-shrinking the view area.
- New: `drawUIOutsideSafeArea`, **corner clipping masks** (iPhone supplies a transparency mask so
  the car can blend CarPlay's rounded corners into its own wallpaper — explicitly motivated by
  "a system where CarPlay is drawn in a window"), **focus transfer** for knob/touchpad cars, and
  status-bar edge override. **Fact** (WWDC23 session 10150, June 2023).

### 2.4 Apple's own product page

Apple's CarPlay-for-automakers page lists, as features a car can support: "wireless connectivity,
multitouch, **dynamic screen sizing**, always-on Siri, and route guidance in your instrument
cluster or head-up display." **Fact** (developer.apple.com/carplay, fetched 2026-11-28).

### 2.5 Reverse-engineered confirmation of the wire format

Independent protocol work (carlink_linux capability reference, 2026-06-23; mib2q-carplay-rgi,
2026) documents on iOS 27:

- `/info` `displays[]` entries: `uuid, widthPixels, heightPixels, widthPhysical (mm),
  heightPhysical (mm), maxFPS, features, primaryInputDevice, edid`, plus (newer)
  `viewAreas[]`, `initialViewArea`, `adjacentViewAreas`, `displayPanels`.
- Per view area: `{originXPixels, originYPixels, widthPixels, heightPixels, safeArea?,
  viewAreaTransitionControl?, viewAreaSupportsFocusTransfer?, viewAreaStatusBarEdge?}`.
- A **HU→phone command `updateViewArea`** (`uuid, viewAreaIndex, adjacentViewAreas,
  animationDurationMillis`) is the runtime resize request; the phone then re-frames that
  display's scenes. It is gated on the `viewAreas` feature token being negotiated at SETUP.
- Hard validation: pixel or physical W/H == 0 fails; pixel area cap `0x900000` (9,437,184 px)
  for H.264. **Fact** as reverse-engineered (label: secondary source), consistent with WWDC.

That is the mechanical answer to "how does the car tell the phone to re-render at the new size":
**either a declared view-area switch (`updateViewArea`) or a new session with new display
properties.** There is no third public path.

---

## 3. How other automakers do it

| OEM / product | Behaviour | Mechanism (best public reading) |
|---|---|---|
| **Toyota/Lexus 2022+** | CarPlay window + Toyota sidebar; chevron inside CarPlay expands | ≥2 view areas + Always-Available button (WWDC19). Sidebar is OEM chrome |
| **Ford SYNC 4 / Bronco 2025** | CarPlay in a window with Ford side panel; "arrows just below the clock" expand it | Same Apple control (owner report 2025-08-28) |
| **Mazda CX-90** | CarPlay full-ish screen; a "Mazda" tile in CarPlay's app grid returns to MMI | OEM app/icon + source switch (owner report 2025-05) |
| **Volvo Sensus (XC40)** | CarPlay fixed to lower half of portrait screen; **no** fullscreen | Single fixed view area — the pre-iOS-13 model, deliberately not upgraded (owner analysis 2019-06) |
| **BMW NBT Evo** | CarPlay renders 1440×540 by default on a 1920×720 panel (black bars); coding `NBT_EVO_FULL_SCREEN_CP` only removes the sidebar; real fix is editing `carplay.ini` `[Screen] Width/Height/PhysicalWidth/PhysicalHeight` → 1920/720/292/109 | HU-side display properties (resolution + mm), **session-level**, no view areas (third-party guide, 2024–2026) |
| **Porsche PCM5 (third-party patch)** | Vendor sells 1920×720 "whole screen, regular icon size" vs 1772×650 "smaller CarPlay icon" | Same: declared pixel canvas + physical size; app-level recompile (vendor FAQ, undated) |
| **Aftermarket AAOS/Linux (Carlinkit, FYT, AllPlay)** | Resolution is a **startup config** (`VideoResolutionWidth/Height`, `--screen WxH`); layout follows what the box reports | Single display rectangle, renegotiated per connection |

Two consistent observations:

- **Windowed CarPlay is normal and Apple-sanctioned** — but the *chrome* around it is always the
  car's compositor, and the *resize affordance* is either Apple's in-video button (needs view
  areas) or the car's own HMI button (needs a session restart or `updateViewArea`).
- **Nobody resizes CarPlay by scaling the video.** They change the declared display geometry.
  Scaling produces blur and wrong touch mapping; every credible implementation re-renders.

---

## 4. Can a head unit add its own fullscreen button?

Yes — and there are exactly two supported ways, depending on SDK generation.

**(A) Modern stack (R15+/iOS 13+): view areas.**
The car declares e.g. view area 0 = `{0,0,1600,720}` (window) and view area 1 =
`{0,0,1920,720}` (fullscreen), each with its own safe area and transition duration. Then:
- the car's own HMI button sends `updateViewArea(uuid, index, adjacent, durationMs)`; or
- CarPlay's own Always-Available button sends the same request; the phone notifies the car of
  the request and streams transition progress so the car can slide its sidebar in sync.
The video stream keeps running; the phone re-lays-out and re-encodes at the new size. **Fact**
(WWDC19/WWDC23 + RE docs). Rotation/resize → the phone re-frames; no reconnect.

**(B) Legacy stack (pre-R15): no in-session resize.**
The display rectangle is fixed at `/info` time. A car-side button can only:
- end the CarPlay session and start a new one with different display properties (visible
  reconnect, audio blip, ~seconds), or
- blit/scale the existing stream into a bigger rectangle (blurry, touch coordinates must be
  remapped by the car; CarPlay's own layout stays small).
There is no public "resize my stream" command for this generation. **Inference** from the
absence of any such command in the public/RE record and from WWDC19's "prior to iOS 13 the size
remained fixed while the session was active".

---

## 5. How CarPlay picks resolution and UI scale (owner's new question)

### 5.1 The model: pixels are the canvas, millimetres are the density

CarPlay is not a bitmap mirror. The phone lays out its UI in **points** and encodes a video at
the **pixel** size the car declares; the car's reported **physical size in mm** tells iOS how big
those pixels are, which drives **scale/density** (and therefore icon size, number of rows, and
whether some display options exist at all). **Fact** (WWDC19 "declares the physical size and
resolution… iPhone will set up an H.264 stream of that size"; every tunable in the field is a
width/height/mm tuple).

Concrete public evidence that **mm changes the UI, not the pixels**:

- A 2026-09-20 reverse-engineering write-up on a cheap CarPlay box: at 800×480 reported as
  152×91 mm, iOS gives a 4×2 launcher and **hides** the Smart Display Zoom setting; reporting
  228×137 mm at the *same* 800×480 gives a **5×3** launcher and exposes the toggle. Pixel size,
  frame rate, UUID and touch metadata were untouched. **Fact** (secondary source, measured).
- iOS 18.4 added a **third row of app icons automatically on larger displays**; iOS 26 adds
  **Smart Display Zoom** (Settings → Display in CarPlay), which the phone only offers on "some
  screen configurations" and which shrinks everything to fit an extra row / a fourth sidebar
  icon / a second widget stack. **Fact** (WWDC25 session 216, June 2025; MacRumors 2025-06-12;
  9to5Mac 2025-09-22).
- BMW's `carplay.ini` exposes exactly four knobs — `Width`, `Height`, `PhysicalWidth`,
  `PhysicalHeight` — and nothing else. **Fact** (third-party guide).
- A Porsche retrofit vendor sells two profiles on the same 1920×720 panel: 1920×720 "regular
  icon size" vs 1772×650 "smaller CarPlay icon". Different canvas ⇒ different layout. **Fact**
  (vendor FAQ), **inference** that both mm and px were changed together.

### 5.2 Is there an Apple-defined list of display classes?

Partly, and it is not public as a table.

- Apple's public statement is generic ("a wide range of screen configurations", "dynamic screen
  sizing"). The HIG page on CarPlay layout was not retrievable during this session (fetch
  returned empty), so treat the commonly repeated "three aspect ratios (5:3, 16:9, 8:3) and four
  resolutions" claim as **unproven** — it comes from a 2022 forum post citing the HIG, not from
  Apple text we could read.
- What *is* observable: real cars and boxes ship 800×480, 960×540, 1024×600, 1280×480, 1280×720,
  1440×540, 1772×650, 1920×720, 2000×1200, 2560×1600-class canvases, and CarPlay accepts them.
  So the practical rule is **"any sane rectangle within the pixel-area cap"**, with layout
  decided by iOS. **Inference** from the field, strongly supported.
- Continental/PSA's own stack has a small enumerated **`eEcranType`** table (§6.2), which is an
  OEM abstraction, not an Apple list. "7SD/7HD" style names are supplier shorthand for
  "7-inch standard-definition / high-definition", not Apple API names. **Inference**.

### 5.3 Can a head unit ask for a bigger logical canvas at the same physical pixels?

Yes, in the only sense that matters: **declare more pixels**. The phone encodes that many pixels
and lays out for them. The panel then either shows them 1:1 (if it has them) or the compositor
downscales. There is no separate "logical size" channel — pixels *are* the logical size. **Fact**
from the display model; **inference** that there is no hidden second canvas.

The knobs, in order of effect:

1. **Pixel width/height** → how much content fits, and the aspect ratio class.
2. **Physical mm** → density/scale → icon and text size, row counts, availability of Smart
   Display Zoom.
3. **iOS 26 Smart Display Zoom** (user-side toggle inside CarPlay) → one step denser, if iOS
   offers it for that reported configuration.

Constraints that cause rejection: zero or absurd dimensions, pixel area above `0x900000`
(9.44 MP) for H.264, unsupported aspect/extreme density, or an OEM stack that only knows a fixed
enum of panel types. **Fact** for the validation rules (RE docs); **inference** for the OEM enum
effect (see §6.2).

---

## 6. NAC feasibility

### 6.1 What the shipped stack actually contains (static RE, this repo)

`decomp/libCarPlayAL.c` / `libCarPlayAppFwkService.c` (Continental `connsvc::carplay::al`, Qt 5.5):

- **`CE_CONF_DisplayProps` is a flat record: 6 × 32-bit + 1 × QString (UUID).** D-Bus
  marshaller at `libCarPlayAppFwkService.c:6168` reads offsets 0x00,0x04,0x08,0x0c,0x10,0x14
  then a `QString` at 0x18. There is **no array, no safe area, no view area, no panel list**.
  **Fact.**
- `CCarPlayConfigurationManager::setClientProperties(quint32, quint32, quint32, quint32)`
  (`libCarPlayAL.c:16256`) fills that record (`{4, 0x1e, …}` = type 4, 30 fps, then four
  dimensions, UUID `e5f7a68d-7b0f-4305-984b-974f677a150b`). It is the only producer. **Fact.**
- `CCarPlayScreenType::identifyDisplayType()` (`libCarPlayAL.c:~47290`) classifies the panel from
  geometry: 1280 with 720 → type 3; **1920 (`0x780`) → type 4, or type 5 if a model string
  contains `"DS"`**; 800 → type 1/2. `setScreenType()` (`:46107`) maps type → **physical mm**:
  type 1 153×92/87, type 2 174×104/98, type 3 199×112/106, **type 4 153×91, type 5 183×109**.
  **Fact** (constants and control flow read directly; the "DS" branch is literal).
- `CCarPlayManagerModel::configureDipo()` (`libCarPlayAL.c:~8510`) then: for `eEcranType` **4 or
  5 only**, it **overwrites the pixel width with `0x4b0` = 1200** (`*(this+0xab4) = 0x4b0`)
  before calling `setClientProperties(width, height, physW, physH)`; and under a second
  condition it forces physical size to 153×87 mm. **Fact** for the assignment; **inference** for
  which struct slot is width vs height (the call passes `0xab4` into the `0x0c` slot and `0xab8`
  into `0x08`, so the field order is `{…, height, width, …}` or the decompiler has swapped them —
  either way one pixel dimension is forced to 1200 on 1920 panels).
- No `viewArea`, `safeArea`, `initialViewArea`, `adjacentViewAreas`, `displayPanels` or
  `updateViewArea` symbol, string or config type exists anywhere in `decomp/`. The Continental
  config vocabulary is `CE_CONF_ScreenProps`, `CE_CONF_SreenType`, `CE_CONF_VideoResolution`,
  `CE_CONF_VideoProperties`, `CE_CONF_DisplayFeatures`, `CE_CONF_SessionCfg` — **all flat**.
  **Fact** (exhaustive grep).
- `libcarplayapi.c` (the HMI-facing wrapper) exposes `setMirroringStartX/Y`, `setMirroringWidth/
  Height`, `setIsHDScreen`, `setClimateAvailability`, `setMirroringPrivacyRestriction`. These
  store plain ints/bools in the object (`this+0x14/0x18/0x1c/0x20`, `this[0x11]`) and emit Qt
  change signals. They are **local compositor/view geometry**, not a CarPlay protocol message.
  **Fact** (bodies are 3–4 instructions); **inference** that the AL uses them to place the video.

### 6.2 What that means

**Verdict: native CarPlay feature *configured* by the OEM — and on NAC only the configuration
half is reachable today.**

- **Toyota-style windowed CarPlay with an in-CarPlay expand button: not achievable on the shipped
  stack by configuration.** It requires ≥2 view areas and the `viewAreas` SETUP token, i.e.
  CarPlay Communication plug-in R15+ and an AL that can express `viewAreas`/`safeArea`. The NAC
  AL cannot even represent it (`CE_CONF_DisplayProps` has no room for it) and never negotiates
  it. **Inference, high confidence** (two independent facts: the flat record and the absent
  vocabulary).
- **Fullscreen CarPlay: achievable in principle, but as a session-level change.** Declare the
  full panel (1920×720) and a matching physical size, then reconnect CarPlay. The car keeps its
  native UI on a hardware key; there is no in-video expand glyph. **Inference** — this is exactly
  what BMW's `carplay.ini` edit does, and the NAC AL takes the same four numbers.
- **The "small window, large UI" the owner sees is probably by design in the shipped code**: a
  1920 panel is declared to the phone as **1200 px wide** with a 153–183 mm physical width
  (≈167–200 dpi equivalent), which yields both a narrow canvas and a large UI. **Inference from
  the forced `0x4b0`.**
- **The cheapest high-value experiment is density, not pixels**: keep the canvas, report a larger
  physical size (e.g. 1920×720 at 292×109 mm, BMW's 12.3" numbers). If the AL passes mm through
  untouched, iOS should pick a denser scale — more content, smaller icons — with no protocol
  change at all. **Inference; unproven on NAC.**

### 6.3 Profiles worth trying (ranked)

| # | Declared canvas | Declared physical | Expected result | Risk / likely outcome |
|---|---|---|---|---|
| **P1** | 1920×720 | 292×109 mm | True fullscreen, same UI scale as a 12.3" BMW; biggest win | Needs the AL to accept 1920 on a 1920 panel (it already special-cases 1920 → type 4/5). Most likely to work; **test first** |
| **P2** | 1920×720 | 153×87 mm (keep current mm) | Fullscreen but very dense/small UI | Could be rejected as implausible density, or look too small |
| **P3** | 1200×720 (today) | 292×109 mm | Same window, smaller UI, more rows/third icon row; no relayout of chrome | Safest experiment: one number (mm) |
| **P4** | 1280×720 | 292×109 mm | Slightly wider window, 1:1 into a 1280-wide area, centred | Classic HD class, likely accepted; needs compositor placement |
| **P5** | 1920×720 with sidebar view area | — | Toyota-style window + expand | **Not possible** without R15+ view areas |

Not worth trying: >1920 widths the panel does not have (the compositor would downscale and touch
mapping must be rescaled); non-integer aspect ratios far from 8:3/16:9; anything above the
9.44 MP cap; declaring 1920×1080 on a 1920×720 panel (aspect mismatch, letterboxing, wrong touch
map).

---

## 7. Layer diagram

```
 ┌────────────────────────────── iPhone ──────────────────────────────┐
 │  CarPlay UI renderer (SpringBoard/CarKit)                          │
 │    • lays out in points; scale from reported mm + px               │
 │    • draws its OWN status bar, incl. the Always-Available resize   │
 │      glyph when the car declared ≥2 view areas  (iOS 13+)          │
 │    • encodes H.264 at exactly the declared pixel canvas            │
 └───────────────▲───────────────────────────────┬────────────────────┘
     touch/HID   │                               │  video (stream 110)
     updateViewArea(uuid,index,dur)              │  + transition progress
                 │                               ▼
 ┌───────────────┴─────────────── Head unit (NAC) ─────────────────────┐
 │  CarPlay AL / receiver  (libCarPlayAL, libNmeCarPlay)              │
 │    • /info: displays[] = ONE rect {w,h,mm,fps,features,uuid}       │
 │    • CE_CONF_DisplayProps = 6 ints + uuid  ← no view areas         │
 │    • eEcranType 1..5 → physical mm; 1920 ⇒ type 4/5, width forced  │
 │      to 1200                                                       │
 │                                                                    │
 │  ┌──────────── Video decoder / compositor ────────────┐            │
 │  │  decoded frame placed at (mirroringStartX/Y,       │            │
 │  │  mirroringWidth/Height) — libcarplayapi            │            │
 │  │  isHDScreen / privacy restriction are local flags  │            │
 │  └───────────────────────┬────────────────────────────┘            │
 │                          │ QML/Qt scene graph                      │
 │  ┌───────────────────────▼────────────────────────────┐            │
 │  │  HMI chrome (Qt 5.5 QML): status bar, tiles,       │            │
 │  │  sidebar, hardware MENU key handling               │            │
 │  └────────────────────────────────────────────────────┘            │
 └────────────────────────────────────────────────────────────────────┘
```

Key point: **the resize button lives in the top box, the sidebar in the bottom box.** On NAC the
top box has only one rectangle to draw into, so there is nothing for the button to switch to.

---

## 8. Exact next checks (static first, then runtime; no QEMU needed for the first four)

**Static (read-only, ~30 min)**

1. `strings` the shipped `libCarPlayAL.so` / `libCarPlayAppFwkService.so` /
   `libcarplayapi.so` from the Wave 4 rootfs for: `viewArea`, `initialViewArea`,
   `adjacentViewAreas`, `safeArea`, `displayPanels`, `updateViewArea`, `drawUIOutsideSafeArea`,
   `cornerMask`, `alwaysAvailable`, `R15`, `CarPlay 10`, `1.0`. Absence of all of them in the
   binary (not just the decomp) settles §6.2.
2. Confirm `CE_CONF_DisplayProps` field order and units by reading the D-Bus introspection XML
   (`com.contiautomotive.cedc` interface) if it ships in the rootfs — that names the six fields
   and removes the width/height ambiguity from §6.1.
3. Find the caller of `CarPlayApi::setMirroringWidth/Height/StartX/StartY` in the QML/Qt HMI
   (grep the QML for `mirroringWidth`, `setMirroring`, `carplayRect`). This tells us whether the
   compositor rect is hard-coded per screen type or computed from the panel.
4. Read `eEcranType` telecoding: which screen type the owner's VIN is coded as (`4`/`5`/"DS"),
   and whether the 1200 override is unconditional for those types.
5. Check the video decoder caps in the AL (`CE_CONF_VideoResolution`, `CE_CONF_VideoFrameRate`,
   `CE_CONF_VideoProperties`) for a maximum accepted width — this is the real ceiling, not iOS.

**Runtime (when a unit and an iPhone are on the bench; snapshot discipline applies)**

6. Capture `/info` from the phone side (USB pcap or the AL's own debug log) during a normal
   session: record `displays[0]` exactly (`widthPixels`, `heightPixels`, `widthPhysical`,
   `heightPhysical`, `maxFPS`, `features`, `uuid`). This is the ground truth for P1–P4.
7. Change **one** number at a time, restart the CarPlay session between runs: (a) mm only
   (P3), (b) px to 1920×720 with BMW mm (P1), (c) 1280×720 (P4). Log what the phone echoes back
   and whether it re-negotiates or refuses.
8. On each run, check three things, not one: the decoded frame size in the AL log, the compositor
   rect actually used, and touch accuracy at the four corners (a mismatch means the car is
   scaling the video and remapping wrongly).
9. Only if the owner also wants the Toyota-style button: verify whether iOS ever sends an
   `updateViewArea`/view-area negotiation to this accessory (it will not, per §6.1) — this closes
   the question with a capture rather than an argument.

**Do not** write firmware/NAND/eMMC, do not touch the shipped QML/binary bytes, and keep
`vehicle_tested=false` until step 7 has actually been run on a car.

---

## 9. Sources (all fetched 2026-11-28)

**Apple (primary)**

- WWDC19 session 252, *Advances in CarPlay Systems* (June 2019) — view areas, safe areas,
  dynamic screen resizing, **Always Available button**, R15 requirement, transition timing,
  encoded-image size notifications. https://developer.apple.com/videos/play/wwdc2019/252/
- WWDC23 session 10150, *Optimize CarPlay for vehicle systems* (June 2023) — windowed CarPlay,
  auto-inset next to widgets, drawUIOutsideSafeArea, corner clipping masks, focus transfer.
  https://developer.apple.com/videos/play/wwdc2023/10150/
- WWDC25 session 216, *Turbocharge your app for CarPlay* (June 2025) — Smart Display Zoom,
  "automatically resized to the new display scale".
  https://developer.apple.com/videos/play/wwdc2025/216/
- Apple Developer, *CarPlay for automakers* — "dynamic screen sizing" among supported features.
  https://developer.apple.com/carplay/

**Toyota / owner evidence**

- r/CarPlay, *Fullscreen button inside CarPlay*, 2025-04-26 (Tundra + Corolla Cross; "inside
  CarPlay above the clock"; Lexus comment 2025-04-27).
- Tundras.com, *Software update* thread, 2024-07-23/24 — OTA 2170, sidebar + "double arrow" →
  fullscreen.
- LandCruiserForum, *Apple Car Play with Toyota App Side Bar*, 2025-01-02 → 2025-05-29 — sidebar,
  expand icon, HU 1810 vs 2036, dealer answer.
- LandCruiserForum, *Switching between CarPlay and Sirius XM*, 2024-08-17 — "expansion arrow top
  left".
- ToyotaNation, *Any trick to make CarPlay full screen in the 12.3" screen*, 2022-04-04 and
  replies 2022-11-29 — pre-2023 cannot; 2023 MY new OS can.
- Toyota multimedia owner's manuals 2023 (Corolla Cross OM0A043U, Highlander OM0E147U) — CarPlay
  is a main-menu source; MENU key returns to the system menu.

**Other OEM / aftermarket**

- Bronco6G, *Unwanted split screen on 12 inch display*, 2025-08-28 — Ford: "arrows just below the
  clock in the top left is the full screen button".
- MBWorld GLE thread, 2021–2023 — aspect-ratio/resolution claim (secondary; **unproven**).
- mtriupgrade.com, *1920×720 Fullscreen CarPlay on BMW NBT Evo* — `carplay.ini`
  `Width/Height/PhysicalWidth/PhysicalHeight`, 1920/720/292/109.
- BimmerTech MMI product pages — 1920×720 / 1440×540 / 1280×480 / 800×480 profiles.
- Innovative Soft NZ FAQ (PCM5) — 1920×720 "regular icon size" vs 1772×650 "smaller icon".
- kacperserewis.net, *Reverse engineering a cheap CarPlay dongle*, 2026-09-20 — physical mm
  changes launcher grid and Smart Display Zoom availability at fixed pixels.
- XDA, *Change the resolution of Carlink 2.0*, 2024-05 — resolution is a startup config.

**Protocol reverse engineering (secondary, but detailed)**

- lvalen91/carlink_linux, `docs/CARPLAY_CAPABILITIES.md`, compiled 2026-06-23 — `/info` display
  dict, `viewAreas` token, pixel-area cap, `updateViewArea`.
- luka-dev/mib2q-carplay-rgi, `docs/cluster-and-rgi/THIRD_PARTY_NAV_APPS.md` — `updateViewArea`
  params and validation, feature-token gating.
- shihabal3amri/DiPlay docs (DeepWiki) — display config plist with view/safe areas, cluster
  stream 111.

**Local (this repo)**

- `decomp/libCarPlayAL.c`: `setClientProperties` :16256, `CCarPlayScreenType::setScreenType`
  :46107, `identifyDisplayType` :~47290, `configureDipo` :~8510.
- `decomp/libCarPlayAppFwkService.c`: `CE_CONF_DisplayProps` marshaller :6168 (6 ints + QString).
- `decomp/libcarplayapi.c`: `setIsHDScreen` :204, `setMirroringStartX/Y` :386/:417,
  `setMirroringWidth/Height` :448/:479.

---

## 10. Fact / inference ledger

| # | Claim | Label |
|---|---|---|
| 1 | CarPlay has a native in-UI "Always Available" resize button when ≥2 view areas are declared (iOS 13+/R15) | **Fact** (WWDC19) |
| 2 | Toyota's expand glyph is that button, not Toyota-drawn | **Inference** (strong: position, behaviour, Ford identical) |
| 3 | Toyota's sidebar is OEM chrome composited beside the video | **Fact**-ish (WWDC model + owner reports) |
| 4 | Toyota's "back to Toyota" is a hardware MENU key and/or an OEM app tile in CarPlay | **Fact** for MENU; **unproven** for the tile's message |
| 5 | CarPlay layout is driven by declared pixels; UI density by declared mm | **Fact** (WWDC19 + measured dongle RE) |
| 6 | iOS 26 Smart Display Zoom is a phone-side, per-vehicle scale step, only offered on some configurations | **Fact** (WWDC25, press) |
| 7 | NAC's `CE_CONF_DisplayProps` cannot express view areas | **Fact** (decomp) |
| 8 | NAC never negotiates `viewAreas`, so no in-CarPlay expand button | **Inference**, high confidence (absent vocabulary; needs the `strings` check in §8.1 to be airtight) |
| 9 | NAC declares 1200 px width on 1920/"DS" panels | **Fact** for the `0x4b0` assignment; field order inferred |
| 10 | Fullscreen 1920×720 is reachable by changing display props + restarting the session | **Inference** (same mechanism as BMW `carplay.ini`) |
| 11 | Density-only change (mm) gives smaller UI at the current canvas | **Inference**, cheap to test |
| 12 | 1920×720 at 292×109 mm is accepted by iOS on this AL | **Unproven** — first runtime test |
| 13 | Any of this has been tried on a real NAC | **No** (`vehicle_tested=false`, `installable=false`) |
