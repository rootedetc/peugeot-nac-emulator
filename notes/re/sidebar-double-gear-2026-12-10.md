# Sidebar double-gear icon — root cause (2026-12-10, offline)

**Verdict: (a) emulator compositor/placement artifact.** The "extra" gear next
to the notification icon in the top-left sidebar is the *real* shipped
right-side status bar's settings button, composited at the left edge instead of
x=1600. Every pixel comes from the shipped HMI; nothing is seeded by our
config, and the shipped QML is behaving as designed. Offline analysis only —
no QEMU, no `prepare_rt`, no firmware/QML/binary edits.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

## 1. Symptom and frames

`evidence/phone-parent-dlt-2026-12-10-slot5/01-phone-open.png`
(sha256 `0a58721394f6381991e81dcc2ad696a09a3435c8ee171afb403071b7f8049ea5`)
shows, in the left 320 px bar, two icons side by side at y=116..167:
a stacked-frames notification icon (x=86..133) and a two-gear settings icon
(x=184..235). The owner reports the gear "should NOT be there".

Compared frames (all 1920x720 RGB):

| Frame | sha256 (file) |
|---|---|
| `phone-parent-dlt-2026-12-10-slot5/01-phone-open.png` | `0a587213…049ea5` |
| `wave5-phone-run15b-2026-12-09/00-carousel.png` | `4b9efb66…b53792` |
| `wave5-phone-run15b-2026-12-09/01-phone-open.png` | `29f234cf…c5d699` |
| `wave5-settings-b9-2026-12-09/00-carousel.png` | `c71ae422…25930` |
| `wave5-settings-b9-2026-12-09/01-settings-open.png` | `bdd8c13c…31cf4` |
| `wave5-settings-b9-2026-12-09/01-settings-home.png` | `bdd8c13c…31cf4` (identical file) |

## 2. Pixel forensics (PIL, exact crops)

Raw-pixel SHA-256 (first 16 hex) of `crop((180,90,260,180))` — the gear region:

| frame | hash |
|---|---|
| slot5 phone-open | `b48fbb46434449f8` |
| wave5 phone-open | `b48fbb46434449f8` |
| wave5 settings-open | `b48fbb46434449f8` |
| wave5 phone carousel | `31d740b0fb40c4f3` |
| wave5 settings carousel | `31d740b0fb40c4f3` |

- The gear region is **byte-identical across three app-open frames from two
  different waves** (Dec 9 phone run15b, Dec 9 settings b9, Dec 10 slot 5) and
  **byte-identical empty** in both carousels (950 of 7200 px differ per pair).
- Full-left-sidebar crop `(0,0,320,720)`: app-open `08a9c77f27b89c5d`, carousel
  `32887ee6e3a0af18`; 1993 px differ.
- Full-frame difference carousel → slot5 app-open is confined to exactly three
  column bands: x=86..133 (notification icon), x=184..235 (gear icon), and
  x=320..1599 (app content). Both icon blobs sit in rows y=116..167 only.
- **Right sidebar `(1600,0,1920,720)` is pixel-identical (diff bbox `None`)
  between carousel and every app-open frame** — the right bar never renders
  anything in these captures. The gear that belongs there is the one appearing
  on the left.

## 3. Source of the gear: shipped RW status bar, not a new artifact

`decomp/statusline/qml/.../qml/StatusBar/RWHDScreenUILogicZ5.qml` (lines 33-58):
the **right** status bar's second row (Item `height: 114` after the 85 px clock
row, i.e. y=85..199) holds `settingsButton` with
`iconSource: "0038_Setting_little"` (the two-gear glyph). The button is
`width: parent.width + 100` with a bare `anchors.horizontalCenterOffset: -50`
(no anchor target, so it is inert) — rendered at viewport origin its icon
centres at x≈210 in bar-local coordinates. The LW bar
(`LWHDScreenUILogicZ5.qml`, lines 34-90) has **no settings button** — only
`notificationButton` (`0917_Notification_Tiny`, `anchors.centerIn: parent` +
`horizontalCenterOffset: -50` → icon centre x≈110, row y=86..200).

Measured against the frames: notification icon centre (109.5, 141.5) and gear
centre (209.5, 141.5) match those two QML definitions exactly, in the same
114 px row, both rendered at viewport origin inside one 320 px strip.

## 4. Mechanism in the emulator compositor

These runs run with `NAC_RT_STATUSBAR_SHOW=1 NAC_RT_COMPOSE=1` (slot-5 console,
`console-final-end.log.gz` line 403) on the shared-pbuffer QPA
(`NAC_RT_PBUFFER_CREATED=1920x720`, twice in the console): every QQuickWindow
renders into one shared 1920x720 pbuffer at the origin.

1. Surfaces are captured on the swap path
   (`emulator-rt/guest-src/nac_stream_bridge.c:2063` → `comp_store`, line 878)
   as **full 1920x720 snapshots** of the shared pbuffer. The 320 px crop and
   left/right side detection exist only in the QImage grab path
   (`comp_store_qimage`, line 1035), which is inactive here: it is gated on
   `NAC_RT_GRAB_STATUSLINE` (line ~2390), that variable is not in the run env,
   and the console has **zero** `NAC_RT_STATUSBAR_GRAB` markers.
2. `comp_recompose_and_send` places role-4 (RW) surfaces at
   `fw - srf->w` (line ~988). For a full-width surface `fw - srf->w = 0`, so
   the RW bar is blitted at the **top-left**, exactly over the LW bar zone.
   The RW bar's gear (rendered at viewport origin, see §3) therefore lands at
   x=184..235, immediately right of the LW bar's notification icon at
   x=86..133 — the "double icon" row the owner sees.
3. Why the carousels look clean: the status-bar screens only render after the
   stock ScreenManager shows them — `NAC_RT_STATUSBAR_SHOW_REQUEST side=LW …
   side=RW … call=1` appears at wave5-phone console line 1219, *after*
   `NAC_RT_COMBINED_CAROUSEL_READY` (line 749). The `00-carousel.png` captures
   predate the status bars' first content render; every capture taken after an
   app opened includes the (persisted) surfaces. The icons are almost certainly
   present on the live carousel too, just after the captured frame.

Corroborating history: `notes/LOCAL-CONTINUE-2026-11-25.md` (§ status-bar
composition experiment, 2026-11-26) already observed a composited frame
showing "a real status-bar QML icon (settings gear)" via the grab path, and
that under `minimalegl` the sidebar windows share one EGL surface.

## 5. Ruled out

- **(b) seeded config/PCL/env flag:** `NAC_RT_SIDEBAR_SETTINGS_APP=0`
  (`run-real.sh:249`, witnesses) only skips the *offscreen SettingsApp service
  instance* so the visible Settings tile can own its D-Bus name
  (`emulator-rt/guest/hmi-start.sh:779-784`); it draws no pixels. No env knob
  draws sidebar icons; the identical icon bitmap across three independent runs
  with different tiles/rules out a per-run seeding artifact.
- **(c) shipped sidebar/statusbar state misbehaving:** the shipped QML is
  doing exactly what it is written to do — an unconditional settings button in
  the RW bar. On the car the (missing) winston compositor would place that bar
  at x=1600; our software compositor is the piece that fails to do so. The
  status bar rendering after `requestShow` is also stock behaviour. Note the
  emulator's bars show *only* the two buttons (no clock/temperature/climate
  groups — their `StatusLineApi.*Visible` flags are false in this
  environment), which is why the misplaced gear is so conspicuous.
- **Random glitch / overlapping streams:** the pixels are deterministic and
  byte-identical across three runs on two days; not a crop/offset race.

## 6. Next action (emulator-side fix; not applied here)

Fix in `emulator-rt/guest-src/nac_stream_bridge.c` (emulator shim, not shipped
firmware): in `comp_recompose_and_send`, when a role-4 surface is full-width
(`srf->w == fw`), crop its right 320 px before blitting (mirror of the
left/right crop already implemented in `comp_store_qimage`), or place role-4
surfaces at `fw - 320` when `srf->w == fw`. Symmetrically, role-3 full-width
surfaces already land correctly at (0,0) but should crop their left 320 px so
stale right-side content cannot leak. Requires a `prepare_rt` rebuild and one
gated run to verify: after the fix the gear must appear at x≈1785..1835
(top of the right bar) and the left bar must keep only the notification icon;
a second discriminator, if the gear instead *vanishes*, is that the RW bar's
content does not survive cropping — then dump the RW item geometry at attach
(`NAC_RT_TRACE_HMI` item tree) to see whether the item renders at viewport
origin (window 320 wide) or at x=1600 in the pbuffer.

Not done in this session: no QEMU run, no `prepare_rt`, no code change — the
fix is left as the documented next action so it lands with its own gated
verification evidence.

## 7. Evidence index

- Frames: `evidence/phone-parent-dlt-2026-12-10-slot5/01-phone-open.png`,
  `evidence/wave5-phone-run15b-2026-12-09/{00-carousel,01-phone-open}.png`,
  `evidence/wave5-settings-b9-2026-12-09/{00-carousel,01-settings-open,01-settings-home}.png`
  (SHA-256s in §1).
- Consoles: `evidence/phone-parent-dlt-2026-12-10-slot5/console-final-end.log.gz`
  (env line 403, `NAC_RT_PBUFFER_CREATED=1920x720`, 6x `NAC_RT_STATUSBAR_ATTACH`
  with two windows per side, zero `STATUSBAR_GRAB`);
  `evidence/wave5-phone-run15b-2026-12-09/console-final-end.log`
  (`CAROUSEL_READY` line 749 < `STATUSBAR_SHOW_REQUEST` line 1219).
- Code: `emulator-rt/guest-src/nac_stream_bridge.c` (compositor, lines 823-1110,
  placement at ~984-995, swap capture at ~2063, grab gate at ~2388);
  `emulator-rt/guest-src/nac_hmi_trace.h` (attach/reparent, lines 1394-1436,
  805-875); `emulator-rt/guest/hmi-start.sh:779-784`.
- Shipped QML: `decomp/statusline/qml/media/datastore/ui/HMIApplications/
  UIFramework/UIFwkApplications/HMIInternalApplication/qml/StatusBar/
  {RWHDScreenUILogicZ5,LWHDScreenUILogicZ5}.qml`.
- Pixel-workspace scratch (crops, console extract): `/tmp/sbgear/` (session-local).
