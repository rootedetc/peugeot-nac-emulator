# SETTINGS_0014 click calibration — offline, 2026-11-29 (fleet2-tour)

**Lane:** `zeron/fleet2-tour` · **Screen:** `SETTINGS_0014SkinLogic.qml`
(palette "Combine Perso") · **Parent:** `SETTINGS_0006SkinLogic.qml`
(Settings → Options) · **Route:** Settings tile → Options panel → one click.
**Honesty:** `vehicle_tested=false`, `installable=false`. No QEMU was started
for this calibration; nothing below is a screen claim. The rectangle is a
**reviewed estimate** with its one unmeasured factor named, and the runtime
witness has stated fallbacks for exactly that factor.

## 1. Why this row

`tools/screen_audit.json` (`gap: subpage_navigation`, 1 row) says the second
tour screen cannot be "deeper in Media": the only statically resolved same-app
edge is `SETTINGS_0014` behind `SETTINGS_0006`, and it is blocked by one missing
fact — reviewed click coordinates. This note supplies them from the shipped QML
plus the shipped binary, and records what is still an estimate.

## 2. What the shipped QML fixes (no guessing)

`SETTINGS_0006SkinLogic.qml` is a `SecondaryScreen` whose single child is

```
SmartGrid {
    itemsInUpperRow: 3
    TwoToneButton { id: settings_options_system_configuration_button ... }   // 1
    TwoToneButton { id: settings_options_language_button visible: SettingsApi.unitsAvailabilityState !== ABSENT }  // 2
    TwoToneButton { id: settings_options_time_settings    visible: SettingsApi.datetime.dateTimeIconVisible }      // 3
    TwoToneButton { id: settings_options_display_control  ... }               // 4
    TwoToneButton { id: settings_options_combine_perso visible: SettingsApi.getCombinePersoAvailable()  onClicked: requestShow(prScreenID_Z1_55) }  // 5
    TwoToneButton { id: settings_options_user_profile_configuration ... }     // 6
}
```

Three buttons per row, so the upper row is (System configuration, Language,
Time/Date) and the lower row starts with (Display control, **Combine Perso**,
User profile). With the items in the upper row all visible, Combine Perso is
the **middle cell of the second of two rows**: `5/6` of the content height.

Visibility is decided at runtime by three service calls:

| Preceding item | Shipped condition | Unmeasured factor |
|---|---|---|
| Display control (4) | always visible | none |
| Language (2) | `unitsAvailabilityState !== ABSENT` | none for Combine Perso |
| Time/Date (3) | `SettingsApi.datetime.dateTimeIconVisible` | none for Combine Perso |

## 3. The shipped binary answers the gate: `getCombinePersoAvailable()`

Disassembly of `usr/lib/libsettingsapi.so.1.0.0` in the 44.07.33.32 rootfs
(`tools/arm_symbol_disasm.py`, ARM mode, file offsets verified against the
section table):

```
_ZN25SettingsApiLowerLayerOvip24getCombinePersoAvailableEv  @0x378c4a7c size=260 (ARM)
 → several qDebug/qWarning helpers, then the data read:
   ...
   ldr r0, [r5, #0xc]     ; settings model member
   cmp r0, #0
   beq 0x378c4b54         ; null -> log path (warning), result r0 = 0
   sub r0, r7, #1         ; r7 was loaded from the "Combine Perso" PCL key slot
   bics r1, r0, ...       ; tests the persisted byte, status flags only
   bne 0x378c4b44
   ...
   mov r0, #0             ; not available
   pool: 0x0002c0e4, 0x00000ad4, 0x00017d40, 0x00017d1c
```

The getter returns the model's own persisted value only; it has **no**
telecoding or vehicle-code gate of its own, so on a clean emulator guest the
button is expected `visible: true`. This is read from bytes, not run: the
runtime witness still requires the click to produce the show.

`tools/arm_symbol_disasm.py` exists because macOS `objdump` cannot open ELF and
REA's ELF profiles need a Linux x64 host; it parses the ELF32 symbol table and
decodes the ARM words of one function (file opened read-only, nothing runs).

## 4. The one unmeasured factor: the UiKit content box

`SecondaryScreen`, `SmartGrid` and `TwoToneButton` are **native** types from
`libdeclarative_uikitplugin.so` (`usr/lib/qt5/qml/UiKit`). That library contains
no QML text; the shipped universe images
(`libuikit_universe_Pixel.so.*`) embed their QML compressed, and `SmartGrid` is
not in `decomp/uikit_declarative.c` (the plugin registers only Base* types). So
the content-box geometry (`content_x`, `content_w`, `origin_y`) is **not**
statically readable in this lane, and the 1280-wide content area referenced by
`nac_tile_router.CONTENT_X0 = 320` is this emulator lane's Windows-HD (WHD)
layout, not something the QML states.

## 5. Reviewed rectangles (committed)

Two steps, both in the app's own 1280x720 surface (the WHD frame minus the
320-px sidebar, i.e. `x - 320`; `click_in_item` does that subtraction and
rejects any point outside 320..1600).

**Step 1 — the Settings tile cell** (`SETTINGS_0006SkinLogic.qml` row). The
Settings tile is the left column of row 2 in the carousel's 3x2 content grid:

```
cell_w = 1280/3 = 426.7 -> 427, cell_h = 720/2 = 360
tile centre (568, 600)  -> app-local (248, 600)
item_bounds [0, 360, 427, 360]
```

**Step 2 — Combine Perso** (`SETTINGS_0014SkinLogic.qml` row), two rows of
three, so the middle cell of row 2:

```
primary (Time/Date visible, 6 items):
  left = 427, top = 360, item_bounds [427, 360, 427, 360], click (960, 540)
fallback ("no_datetime", 5 items, Time/Date hidden):
  left = 0,   top = 360, item_bounds [0, 360, 427, 360],   click (533, 540)
```

`y = 540` is the same pixel under a 720 or 721 row basis, so the reviewed
rectangles are insensitive to that off-by-one; `hit_normalisation` records it.

**Claim of the rectangle:** the geometry follows from the shipped QML grid
(three items per upper row, `SETTINGS_0006SkinLogic.qml` lines 17-27) and the
lane's documented content area. **Not claimed:** that it is the vehicle's
pixel-perfect hit box, or that the buttons are visible on the guest.

## 6. Click attempts and how a miss is resolved

A reviewed entry may carry `xy_attempts`: extra placements, each with its own
`item_bounds` and its own click. `screen_tour_witness.Tour` tries them in
order from the same panel, moving to the next only when the current screen's
exact QML filename has not appeared in a fresh `requestShow` after
`TOUR_ATTEMPT_WAIT` seconds (default 12). A late show from an earlier attempt
still completes the step, and `attempts_used` is written into `screen.json`
so the run says which placement worked.

`validate_manifest` rejects (a) a fallback whose point is outside its own
rectangle, (b) two placements with the same name, and (c) a placement name
that is not an identifier; a fallback can never be validated against the
primary estimate.

## 7. What the committed manifest rows mean

Route `screen_tour_witness.route(m, 'SETTINGS_0014SkinLogic.qml')` now returns:

```
SETTINGS_0006SkinLogic.qml  reviewed  xy [568, 600]  bounds [0, 360, 427, 360]
SETTINGS_0014SkinLogic.qml  reviewed  xy [960, 540]  bounds [427, 360, 427, 360]
                            fallback  no_datetime xy [533, 540] bounds [0, 360, 427, 360]
```

* `tools/screen_tour_manifest.json` keeps both rows at
  `status: reviewed_coordinates`, with the rectangles above and
  `source: notes/settings-0014-calibration-2026-11-29.md §5`.
* `build_screen_tour.build(ui, reviewed=manifest)` keeps a reviewed entry from
  its committed row (every unreviewed row is regenerated), so the static
  build and the runtime witness share one source of truth. The manifest test
  rebuilds from itself and must be byte-identical.
* `screen_tour_witness.validate_manifest` requires `status`, a WHD `xy` and an
  `item_bounds` cell inside the app surface for every reviewed entry, and each
  fallback must hit its own cell or the manifest is rejected.

**Claim of this note:** the parent edge exists in shipped QML, the visibility
gate returns a persisted value, and both click rectangles are reviewed with
one named estimate. **No-claim:** that the screen is shown, that the
rectangles are the vehicle's, and that the button is visible on the guest;
all three are for the gated run (`evidence/tour-settings0014-*`).

`vehicle_tested=false`, `installable=false`, QEMU not used offline.
