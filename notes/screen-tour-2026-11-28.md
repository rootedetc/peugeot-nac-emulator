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
same-app subpage click. A manifest override can record calibrated
coordinates with `status: reviewed_coordinates` on a `click` entry.
The QML object ID and its source identify what to look for while calibrating.
Sidebar and service-driven routes require additional drivers.

## First runtime probe

From the repository root, rebuild the guest runtime to include the
opt-in capture sequence trace. Use a fresh evidence directory.

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
python3 tools/screen_tour_witness.py --run --screen MEDIA_0001SkinLogic.qml \
  --evidence evidence/screen-tour-media-1
```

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

The largest known data gap is the **NDS map dataset** for the 117 Nav
SkinLogic files. The Nav work reported in `db572e3` reached the shipped
NavKit code with the navigationcore services available. It reports a 16 KB
`PSA.NKS` placeholder and requires a compatible owner-supplied map SD
dataset. Vehicle/CAN HVAC state, paired-phone data, media library state
and Internet content are separate prerequisites.

## Static verification

```sh
python3 tools/screen_tour_witness.py
python3 -m unittest discover -s tools -p test_screen_tour.py
python3 tools/full_os_witness.py --self-test
```

This lane ran no QEMU and produced no runtime screenshots.
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
