# Settings tour route repair + B9 markers — offline, 2026-12-09 (L5)

**Lane:** `zeron/w5-l5-route` · **Worktree:** `/private/tmp/nac-w5/l5-route` ·
**Base:** `origin/main` @ `3ba3a57f` · **Code commit:** `f5f01b85`.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. **No QEMU was started for this task**; nothing
below is a screen claim. Every rect is a reviewed estimate on the emulator's
1280x720 app surface, not a vehicle measurement.

## 1. Root cause (the 2026-12-09 L5 no-claim)

`tools/screen_tour_manifest.json` carried the `SETTINGS_0006SkinLogic.qml`
row as a **second carousel tile click**:

```
parent  MenuPopup_GeneralMenuLogic.qml
entry   reviewed_coordinates  tile(settings)  xy [568,600]  bounds [0,360,427,360]
```

That is the same click the `SETTINGS_0003SkinLogic.qml` tile root already owns.
`screen_tour_witness.route()` walked `SETTINGS_0014 -> SETTINGS_0006 ->
carousel` and returned `[SETTINGS_0006, SETTINGS_0014]`. The tour's first step
is capture-only: it waits for the next screen's exact
`NAC_HMI_TRACE requestShow name=SETTINGS_0006SkinLogic.qml`. The tile click
actually raises the app's primary panel, and the L5 console shows
`requestShow name=SETTINGS_0003SkinLogic.qml` repeatedly. `SETTINGS_0006` can
never appear, so the step timed out as
`not_attempted: timeout or app lost focus` (`tour-run.json` status
`no_claim`). The B9 profile-name work was never reached.

## 2. The shipped Settings graph

Read from the shipped QML (`firmware/w4-44.07.33.32/.../HMIApplications/Settings/qml/SettingsHMILib/`):

```
carousel Settings tile  --sltRequestShowSettingsPrimaryPanel()-->  SETTINGS_0003
    (PrimaryScreen, "User profiles")
  bottomArea leftButtonArea LabelButton  settings_1001_Button_SecondaryAccess
    onClicked: screenManager.requestShow(prScreenID_Z1_11)
    //Open secondary panel: SETTINGS_0006_SecondaryPanel
                                                              -->  SETTINGS_0006
    (SecondaryScreen, "Settings Options panel", SmartGrid 3+3)
  settings_options_combine_perso
    onClicked: screenManager.requestShow(prScreenID_Z1_55)
                                                              -->  SETTINGS_0014
    (ConfirmableSecondaryScreen; onConfirmed requestHide(prScreenID_Z1_55))
```

`prScreenID_*` are native enum registrations (no QML string), so the edge is
proven by the QML comment and the child's own `requestHide` round trip, not by
resolving the enum name.

## 3. Corrected route

`route(SETTINGS_0014SkinLogic.qml)` is now:

```
SETTINGS_0003SkinLogic.qml  existing_tile_route  xy [568,600]
SETTINGS_0006SkinLogic.qml  reviewed  xy [432,670]  bounds [0,621,224,99]
                            requestShow(prScreenID_Z1_11)
SETTINGS_0014SkinLogic.qml  reviewed  xy [960,540]  bounds [427,360,427,360]
                            requestShow(prScreenID_Z1_55)  fallback no_datetime (533,540)
```

Manifest diff for the `SETTINGS_0006` row:

```diff
- "parent": ".../Carousel/MenuPopup_GeneralMenuLogic.qml"
- "kind": "click", "target": "settings_tile_cell", "target_type": "tile",
- "xy": [568,600], "item_bounds": [0,360,427,360], "action": "tile(settings)"
+ "parent": ".../SettingsHMILib/SETTINGS_0003SkinLogic.qml"
+ "kind": "click", "target": "settings_1001_Button_SecondaryAccess",
+ "target_type": "qml_text_key",
+ "xy": [432,670], "item_bounds": [0,621,224,99],
+ "action": "requestShow(prScreenID_Z1_11)"
```

### 3.1 Where the rectangle comes from

Measured offline from the real L5 frame
`evidence/wave5-settings-b9-2026-12-09/01-settings-open.png` (1920x720 WHD; the
app surface is the middle 1280 px after the 320-px sidebar):

* bottom separator line at `y = 621`; the footer is `y 621..720`;
* the left button area ends at WHD `x = 544` (app 224 = `dpiPx(140) x 1.6`);
* its label text occupies WHD `x 349..514` (centre 431.5) and `y 654..686`
  (centre ~670), i.e. the label is centred in the 224-wide button;
* click centre: WHD `[432,670]`; conservative hit cell `[0,621,224,99]`
  app-local.

The `1.6` DPI factor is the one the frame itself exhibits (480-dpi right area
renders 768 px). The y centre is insensitive to the exact footer height (any
row >= 50 px contains 670).

## 4. Fail-closed semantics kept

* `route()` still requires exactly one reviewed entry per row and no cycle; a
  route whose hop cannot be proven no-claims, never passes.
* `validate_manifest()` now **rejects a second tile entry for one stream** -
  the exact old shape is a hard error, not a silent no-claim.
* `qml_edge_problems(manifest, ui_root)` (offline helper, used by tests)
  requires each reviewed in-app hop to be a real `requestShow(...)` in the
  parent QML, evidenced as that child by a nearby comment or a `requestHide`
  round trip.
* `build_screen_tour.build(ui, reviewed=manifest)` keeps a reviewed edge the
  static pass cannot attribute instead of regenerating the row as unresolved;
  the manifest rebuild is byte-identical (tested when the UI extraction is
  present).

## 5. Markers wired for the L5 accept

### 5.1 RCT declaration without sqlite3

The shipped rootfs has no sqlite3 CLI, so `17-pcl-fixture.sh` used to print
`NAC_PCL_FIXTURE_RCT_UNVERIFIED ... reason=no-sqlite3` and never the accept
marker. New fallback: compare `sha256sum` of the staged RCT with the packed
`rct-factory-settings-b9.itz` (both in the guest; the fixture's rows are
verified on the host by `tools/settings_b9_contract.py` and
`tests.test_settings_b9`):

* equal -> `NAC_PCL_FIXTURE_RCT_UNIT unit=ovip-sys-hmi-settings rows=3 responsible=ovip-sys-hmi-settings proof=sha256-eq-source sha256=<digest>`
* different -> `NAC_PCL_FIXTURE_RCT_UNVERIFIED ... reason=sha256-mismatch`
  (fatal, only `reason=no-sqlite3` has the read-back fallback).

The sqlite3 branch is kept first when the CLI exists.

### 5.2 Shipped PCL identity line

`pclInitLibrary => Application: ovip-sys-hmi-settings` is a DLT log.
`six_tile_witness` defaults `NAC_RT_DLT=0` for UART stability, so the L5 run
could never show it. `settings_b9_witness.print_command()` now includes
`NAC_RT_DLT=1`, and `marker_problems()` **requires** the shipped identity line:
the seeder is our own LD_PRELOAD, so its lines alone do not prove the shipped
Settings process uses the unit.

### 5.3 Profile-name row

`NAME_REGION_APP` was `[940,380,1270,460]`, derived from a 480-**px** right
area; the shipped `rightArea` is `dpiPx(480)` = 768 px at factor 1.6, so the
region missed where the label is drawn. Recalibrated to
`[730,330,1260,440]` with `STATUS_REGION_APP = [730,280,1260,335]` as the
positive control. On the real L5 frame: status row ink=1734 text=1392; name row
ink=0 text=0.

The checker now reports `pixels.name_row.label` as
`text | empty | missing | unreadable`:

* `empty` - the primary panel renders (status row has ink) but the name row is
  blank (active profile Common, or the name was not read);
* `missing` - the status row is blank too, so this is not the primary panel;
* `unreadable` - ink present but no text mass: recalibrate the region.

**Remaining no-claim:** actual name ink needs a non-Common active profile. The
active-profile persistence key is not decoded, and the profile buttons in
`SETTINGS_0003`'s bottom row are not a rowed tour step (a click there does not
`requestShow` a new screen). One gated calibration run is needed to add that
step; the checker now says `label_empty` instead of a vague blank region so the
run is actionable.

## 6. Tests (offline, no QEMU)

```
python3 -m unittest tests.test_settings_b9 tests.test_screen_tour_coverage \
  tests.test_screen_audit tests.test_pcl_fixture_spec tests.test_rct_fixture \
  tests.test_settings_b9_forward tests.test_b8_det_forwarding
  -> Ran 131 tests ... OK
python3 -m unittest discover -s tools -p 'test_screen_tour*.py'
  -> Ran 57 tests ... OK
```

New pins: SETTINGS route is
`[SETTINGS_0003, SETTINGS_0006, SETTINGS_0014]`; a duplicate tile entry is
rejected; reviewed hops exist in the shipped QML (skipped without the UI
extraction); the sha256 RCT marker passes and a mismatch stays fatal; the
shipped identity line is required; the name row classifies
text/empty/missing/unreadable.

Documented pre-existing failures ignored: `test_nav_strace_prep`,
`test_climate_entry_budget...r3_switch`.

## 7. Rerun line (L5 settings B9)

`$SLOT` is the gate slot (the L5 run used 6). Only `NAC_RT_DLT=1` is new vs the
2026-12-09 card; `NAC_RT_MEM=1G` keeps that run's setting
(`--print-command` prints the tool's canonical 512M variant).

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_MEM=1G NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 \
NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_PROFILE_NAMES=1 \
NAC_RT_DLT=1 python3 -u tools/screen_tour_witness.py --run \
  --screen SETTINGS_0014SkinLogic.qml --evidence /tmp/w5/set-b9-$SLOT

python3 tools/settings_b9_witness.py --evidence /tmp/w5/set-b9-$SLOT \
  --out /tmp/w5/set-b9-$SLOT/b9.json
```

Expected route: `SETTINGS_0003 -> SETTINGS_0006 -> SETTINGS_0014`. A run
without DLT stays a no-claim on the shipped-identity marker by design.
