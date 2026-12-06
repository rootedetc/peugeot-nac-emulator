# W4 screen tour · 2026-11-28

The static manifest is `tools/screen_tour_manifest.json`. It is generated
from the extracted UI for firmware 44.07.33.32. Each row records a
UI-relative QML path, a title, the original title key when available, its
entry candidates and their sources, and data dependencies. When QML has no
usable title string, the inventory uses the screen context or filename.
The data column gives the owning service family, with referenced QML APIs
recorded separately. Individual screens can still need specific data states.

| Count | Meaning |
|---:|---|
| 505 | Inventory rows |
| 485 | All shipped `*SkinLogic*.qml` paths, including 21 layout variants |
| 406 | SkinLogic files in the six-tile, climate, and shell candidate inventory |
| 79 | SkinLogic files in adjacent applications |
| 20 | Additional shell and system popup QML paths |
| 6 | Tile launch probes with existing NACI coordinates |
| 5 | Destinations with QML-derived click candidates, all with unproven coordinates |
| 0 / 485 | Screens verified by this witness in the static lane |

The six tile coordinates come from `nac_tile_router.whd_center`. The
screen name expected for each probe is a static candidate, particularly for
Apps, Phone and Nav. A different guest screen name fails the probe. The
subpage candidates use explicit named screen IDs or matching
`requestShow` and `requestHide` IDs in the same QML library. For example,
Media's `media_3083_Button_PlayByMode` has a candidate route to
`MEDIA_0093SkinLogic.qml`. Existing navigation implemented inside native
APIs, variant selection, or dynamic models is unresolved where the QML
fails to identify the destination. A missing parent or target means that
the available static evidence could not determine the edge.

The status-bar rows include the clock and temperature group dependencies.
Their QML broker URLs are recorded under the owning sidebar because the
corresponding group files were absent from this extraction. Climate and
service-driven popups still require live providers and reviewed entry
triggers. The current runner executes one tile-to-screen route per boot.
It rejects unresolved edges and requires reviewed WHD coordinates for each
same-app subpage click. A manifest override requires
`status: reviewed_coordinates`, a WHD click `xy`, and `item_bounds`
as app-local `[x, y, width, height]`. The runner checks the point after
the viewer's `subtract320` transform and checks it again before sending NACI.
The right and bottom edges are exclusive. Sidebar and service-driven
routes require additional drivers.

## Offline calibration

| Destination | QML geometry and remaining dependency | Verdict |
|---|---|---|
| `MEDIA_0093` | Standard parent fills the UiKit content slot. The item starts at `dpiPx(330), dpiPx(300)`, width `dpiPx(190)`, with implicit height. DS centers it and uses `primarySecondaryInfoLoader.bottom`. Need the slot origin, DPI, item height, and the active source feature flag. | Unproven |
| `RADIO_0056` | First `leftButtons` item in a `ColumnScreen`, using its parent's width. `leftButtonAreaWidth` is `dpiPx(170)`. Need the UiKit parent placement and button height. Radio has no tile stream. | Unproven |
| `SETTINGS_0013` | First item in a vertically centered column, `262 × 70` DPI units. DS uses `262 × 68` and a style margin. Need the content slot rectangle, DPI, and `hasMultipleAmbiances`. | Unproven |
| `SETTINGS_0014` | Fourth declared button in a three-item upper-row `SmartGrid`. Need the grid cell geometry, visibility of preceding items, and `getCombinePersoAvailable()`. | Unproven |
| `HMI_2114` | WHD local item is `[-100, 0, 420, 114]` in a parent at `[0, 86]`. The visible left-sidebar intersection is `[0, 86, 320, 114]`, center `(160, 143)`. The SD variant uses a state-dependent layout. | WHD geometry proven statically. Both routes remain unproven. |

The shipped QML tree contains no QML definitions for the imported UiKit
`PrimaryScreen`, `ColumnScreen`, and `IconLabelButton` types. Their unresolved
geometry stays symbolic in the manifest. No subpage has been marked runnable.

## First runtime probe

From the repository root, rebuild the guest runtime to include the
opt-in capture sequence trace. Use a fresh evidence directory.

```sh
python3 tools/prepare_rt.py
python3 tools/screen_tour_witness.py --run --screen MEDIA_0001SkinLogic.qml \
  --evidence evidence/screen-tour-media-2
```

The first command must be the **full** build, not `NAC_RT_MINIMAL=1`. The
guest loads `/tmp/nac/libNacStreamBridge.so`, packed from
`emulator-rt/guest/`, and only the default build writes that path: the
minimal variant lands in `emulator-rt/build/libNacStreamBridge.minimal.so`
and never reaches the payload. A minimal-only build therefore packs a bridge
without `NAC_TOUR_GL_FRAME`, and the run fails closed at the
post-show GL-sequence check even though every click and `requestShow` was
fine. The trace line itself is compiled unconditionally (non-diag) and is
printed only when the guest sees `/tmp/nac/screen-tour-trace`, which the
runner touches after `NAC_RT_COMBINED_CAROUSEL_READY`.

The runner acquires `tools/qemu_gate.sh` and delegates boot, tile input and
guest HOME verification to `six_tile_witness.py`. For every step it
requires accepted NACI input, the exact QML filename in a guest
`requestShow`, and a later guest GL capture marker with the exact raw
app-stream sequence. Subpages also require a new frame whose pixels differ
from the parent frame. The runner writes per-step PNG, raw PPM, guest log
and JSON. It uses the full OS witness PPM parser to verify the RGB SHA-256,
size and nonblack threshold. A successful run requires all steps plus the
original witness HOME and G8 checks. This is a trace-and-frame assertion.
Screen-specific content assertions, such as a rendered clock value or a
navigation route, remain separate acceptance work.

Expected evidence for the first probe:

- Guest console shows `NAC_RT_COMBINED_CAROUSEL_READY`, then `TOUR_TRACE_READY`.
- The tile witness reports the Media click with `queued=True`.
- The Media app log includes `NAC_RT_BRIDGE_LOADED` and `NAC_RT_GLDIAG swap#`.
  The per-step `guest.log` must include
  `NAC_HMI_TRACE requestShow name=MEDIA_0001SkinLogic.qml id=<non-null>`,
  followed by `NAC_TOUR_GL_FRAME seq=<n>`. The raw Media frame must carry
  that exact sequence, and its PPM must match the recorded SHA-256 and
  meet the Media threshold of 8,000 nonblack pixels.
- HOME is the vehicle's own input command, not a screen control: the runner
  sends the stock `sh /tmp/nac/nac-home-cmd.sh 32` (broker
  `sltForceInputNotification` V:s:HMIInternalApplication i:32 -> CommandManager
  -> `requestShow(HMI_2115)`) and requires `NAC_TILE_HOME_CMD sent=1 ... reply=ok`.
  The proof is counted, not inferred: `requestShow name=MenuPopup_GeneralMenuLogic.qml`
  occurrences in the HMI log must be strictly larger than the count taken
  before the command. `NAC_TILE_HOME_GUEST` is the alternative marker; host
  viewer focus is never evidence. A passing run ends with `SIX DONE pass=True`.
- `tour-run.json` records the route and every step as `captured`, `attempted`
  or `not_attempted`. The child leaves it `no_claim`; only the host's final
  summary check can mark the run `verified`. A failed boot retry keeps its own
  `-attemptN` directory, and the final record is written where the summary
  actually lives, so a stalled first attempt cannot hide a later pass.

The largest known data gap is the **NDS map dataset** for the 117 Nav
SkinLogic files. The Nav work reported in `db572e3` reached the shipped
NavKit code with the navigationcore services available. It reports a 16 KB
`PSA.NKS` placeholder and requires a compatible owner-supplied map SD
dataset. Vehicle/CAN HVAC state, paired-phone data, media library state
and Internet content are separate prerequisites.

## Machine-checked coverage (2026-12-06)

`tools/screen_tour_coverage.py` is the machine check between the 505-row
manifest and runtime evidence. It scans `evidence/**/tour-run.json` records
written by the tour witness and re-verifies, rather than trusts, every capture:
manifest fingerprint, exact resolved route, PPM RGB SHA-256 and 1920x720
dimensions, PNG dimensions, `screen.json` identity, guest `requestShow` plus
`NAC_TOUR_GL_FRAME` sequence, and the existing fail-closed summary/HOME verdict.
A record that claims `verified` while any check fails is rejected as evidence.

Every manifest row gets exactly one status: `verified`,
`captured_unverified`, `frame_only_no_claim`, `attempted_unverified`,
`evidence_rejected` or `unattempted`. The denominator is the full 505 rows /
485 SkinLogic files, not
only the routes that are currently runnable, so unreached screens stay
explicit. Ordinary open-frame PNGs (such as the legacy Media/Phone/Settings/Apps
first frames) never become verified: they are listed as
`frame_only_no_claim` after their file and dimensions are checked. Only a
`tour-run.json` route record can become verified, and a `no_claim` run never
does.

The committed baseline is `tools/screen_tour_coverage.json`:
**0/505 rows verified, 0/485 SkinLogic**. Of the 505 unverified rows, 5 are
explicit `frame_only_no_claim` legacy first frames (Media, Phone, Settings,
Apps, carousel), 1 is an `attempted_unverified` blocked Nav run, and 499 are
`unattempted`. Eight rows have a resolved runnable route. This is a coverage
baseline, not a screen claim.

```sh
python3 tools/screen_tour_coverage.py --check
```

`--check` exits non-zero when the committed report and the evidence disagree.
A failed tour boot still writes `tour-run.json`, with each step explicitly
`captured`, `attempted` or `not_attempted` and a no-claim reason. No QEMU is
started by this tool.

## Static verification

```sh
python3 tools/screen_tour_witness.py
python3 -m unittest discover -s tools -p test_screen_tour.py
python3 -m unittest discover -s tests -p test_screen_tour_coverage.py
python3 tools/screen_tour_coverage.py --check
python3 tools/full_os_witness.py --self-test
```

This lane ran no QEMU and produced no runtime screenshots.
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
