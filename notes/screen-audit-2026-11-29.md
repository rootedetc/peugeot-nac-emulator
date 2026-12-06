# Screen audit — every shipped screen, its route, service and blocker

**Generated** by `python3 tools/screen_audit.py` on 2026-11-29; source `tools/screen_tour_manifest.json` (fingerprint `635bd891a7c5e5bc`). Data: `tools/screen_audit.json` (size it with `wc -l`: it must never be prettified without a size note, 505 rows is large).

**No QEMU was started in this lane and nothing here is screen evidence.** Every row is a static fact read from the shipped QML tree plus the notes cited inline. Runtime coverage is **0/485**: no `*SkinLogic*` screen has a committed per-screen frame, so the tour fails closed.

### What to do next, honestly

Only **6** screens (the carousel tile roots) can be driven by the current tour harness tonight. Of those, 5 have a committed first frame and no remaining static blocker except HOME/data; Nav aborts. **Zero** of the 485 has a per-screen frame. Everything else needs a new capability first:

| Capability | Unblocks rows |
|---|---:|
| new app port + launcher | 381 |
| map-match provider + NDS dataset | 117 |
| data provider (real interface) | 5 |
| reviewed click coordinates | 2 |

So the second screen of the tour is not "deeper in Media" -- it is **the first in-app subpage**, and that needs one reviewed click rectangle. The largest single block (Nav, 117 rows) is blocked by a dataset, not by emulator code.

## 0. Denominators

| Quantity | Count |
|---|---:|
| Manifest rows | 505 |
| Shipped `*SkinLogic*.qml` | 485 |
| Scope `tour` | 426 |
| Scope `adjacent` | 79 |

Gap class (first blocking dependency, priority order):

| # | Gap class | Rows | Meaning |
|---:|---|---:|---|
| 0 | `framebuffer` | 109 | no runtime framebuffer path for this app (no tile stream / no app port) |
| 1 | `service_owner` | 272 | never launched in any committed lane |
| 2 | `map_dataset` | 117 | navigation app aborts: GenKit map-match provider unowned + NDS dataset absent |
| 3 | `subpage_navigation` | 2 | parent screen routed; subpage click geometry unproven |
| 4 | `screen_data` | 5 | screen reachable; contents empty without data |

Route class:

| Route class | Rows | Meaning |
|---|---:|---|
| `tile` | 6 | tile click already routed by nac_tile_router (NACI + shipped app show) |
| `tile_subpage` | 3 | in-app click; manifest edge unproven (needs reviewed coordinates) |
| `launcher` | 78 | QML loaded by an app that has no tile stream (launcher/driver needed) |
| `none` | 418 | no route: no tile, no parent edge, no loadable owner |

Committed runtime status of the exact QML row:

| Status | Rows |
|---|---:|
| `open` | 5 |
| `blocked` | 1 |
| `not_attempted` | 499 |

## 1. App coverage

Per-QML app record, plugin variants kept apart (§1b rolls them up):

| App record | Rows |
|---|---:|
| NavigationApp | 117 |
| PhoneApplication | 72 |
| DriveApplication | 61 |
| MediaApp | 27 |
| SwlUpdater | 25 |
| ClimateApplication | 24 |
| SettingsApp | 24 |
| DriveApplication (Multidrive plugin) | 20 |
| InternetApplication (Connectivity plugin) | 20 |
| InternetApplication | 19 |
| HMIInternalApplication | 15 |
| RadioApp | 14 |
| AAuto (Android Auto) | 8 |
| AudioApp | 8 |
| HMIInternalApplication (system popups) | 8 |
| CarPlayApplication | 7 |
| SpeechApplication | 7 |
| MirrorLinkApplication | 6 |
| WebBrowserApplication | 6 |
| InternetApplication (Onstar plugin) | 5 |
| SemApplication | 4 |
| InternetApplication (ATB plugin) | 3 |
| InternetApplication (ConnectionManager plugin) | 2 |
| InternetApplication (USBManager plugin) | 2 |
| InternetApplication (TM service plugin) | 1 |

### 1b. App roll-up (stream owner)

| App | Rows |
|---|---:|
| NavigationApp | 117 |
| DriveApplication | 81 |
| PhoneApplication | 72 |
| InternetApplication | 52 |
| MediaApp | 27 |
| SwlUpdater | 25 |
| ClimateApplication | 24 |
| SettingsApp | 24 |
| HMIInternalApplication | 23 |
| RadioApp | 14 |
| AAuto | 8 |
| AudioApp | 8 |
| CarPlayApplication | 7 |
| SpeechApplication | 7 |
| MirrorLinkApplication | 6 |
| WebBrowserApplication | 6 |
| SemApplication | 4 |

Navigation carries the single largest block and the only app whose show path aborts (`evidence/nav-rct-9`: `NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation`); its 117 rows all sit behind `map_dataset`.

## 2. Tour plan (priority order)

The tour runs one route per boot. `tile` rows are reachable **now** with the current apps (the click is already routed by `nac_tile_router`, and `NAC_HOME_HKS=1` HOME is one filter stage from closing — see `notes/FLEET-BRIEF-2026-11-29.md`). The `screen_data` rows need data, not navigation. Everything below is unreachable until its blocker clears.

### P0 — tile roots reachable now (6)

| Screen | App | Route | Index | Evidence today |
|---|---|---|---|---|
| `NAVIGATION_0001SkinLogic.qml` | NavigationApp | tile | nav | blocked — `evidence/nav-rct-9/summary.json` |
| `INTERNET_0005SkinLogic.qml` | InternetApplication | tile | apps | open — `evidence/w6-app-lucshow-6/01-apps-open.png` |
| `DRIVE_0001SkinLogic.qml` | DriveApplication | tile | drive | not_attempted |
| `MEDIA_0001SkinLogic.qml` | MediaApp | tile | media | open — `evidence/r25/01-media-open.png` |
| `PHONE_0004SkinLogic.qml` | PhoneApplication | tile | phone | open — `evidence/r32/01-phone-open.png` |
| `SETTINGS_0003SkinLogic.qml` | SettingsApp | tile | settings | open — `evidence/guard-settings/01-settings-open.png` |

### P1 — subpages behind a routed tile (geometry needed)

2 row(s) have a resolved same-app parent but no reviewed click. Each is cheap once its parent route is proven (one reviewed rectangle).

| Screen | Parent | Needed |
|---|---|---|
| `SETTINGS_0014SkinLogic.qml` | `HMIApplications/Settings/qml/SettingsHMILib/SETTINGS_0006SkinLogic.qml` | reviewed WHD xy + `item_bounds`, then `screen.json` + PPM |
| `SETTINGS_0006SkinLogic.qml` | `HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/qml/Carousel/MenuPopup_GeneralMenuLogic.qml` | reviewed WHD xy + `item_bounds`, then `screen.json` + PPM |

**Caveat (honest limit of the static pass):** the manifest only records 2 same-app parent edge(s). The remaining 272 non-root rows have *no* static show edge at all -- their navigation is either native C++ (`requestShow` with a computed id), variant selection, or a dynamic model. Those are not "no parent"; they are "edge not resolvable from QML". A runtime `NAC_RT_HMI_TRACE` capture per app is what turns them into edges; nothing here invents one.

### P2 — data-dependent rows (reachable, contents empty)

5 rows. Service family per lane:

| Lane | Rows | Service |
|---|---:|---|
| `apps` | 1 | InternetDataService, connectivity/Wi-Fi, app content (notes/data-providers-2026-11-28.md §D) |
| `drive` | 1 | vehicle configuration, CAN/sensor state, drive mode |
| `media` | 1 | mms / com.contiautomotive.Multimedia + MediaAppLogic PCL keys (notes/data-providers-2026-11-28.md §A) |
| `phone` | 1 | Bluetooth HFC handset, telephony + Addressbook service |
| `settings` | 1 | PCL settings persistency + DateTimeService (notes/data-providers-2026-11-28.md §B) |

### P3 — no framebuffer path (need an app port + launcher)

| App | Rows | First step |
|---|---:|---|
| SwlUpdater | 25 | out of the current 1:1 matrix (update UI) |
| ClimateApplication | 24 | port exists in nac-tile-apps.sh (5562); the launcher now waits on the owned `com.ovip.hmi.ClimateService`, but no kept run has printed the ownership answer (runs 5/6, run8 no-claim) |
| RadioApp | 14 | `nac_radio_mock.c` exists; add a 55xx port + launcher |
| AAuto (Android Auto) | 8 | research path only (`stage_aa_candidate.py`) |
| AudioApp | 8 | AudioManager + null PulseAudio sink; add port + launcher |
| CarPlayApplication | 7 | `com.ovip.carplay.CarPlayQtService` owner=0 (`evidence/carplay-stock-mac1/NOTES.md`); geometry unproven |
| SpeechApplication | 7 | out of scope until the six tiles are green |
| MirrorLinkApplication | 6 | out of scope until the six tiles are green |
| WebBrowserApplication | 6 | needs a browser + connectivity provider |
| SemApplication | 4 | out of scope until the six tiles are green |

### P4 — never-launched services and edges not statically resolvable

| App | Rows | Why not yet |
|---|---:|---|
| PhoneApplication | 71 | tile lane never sends `sltShowPhoneScreen(n)`; root frame only |
| DriveApplication | 60 | tile lane never sends `sltShowDriveScreen(n)`; only the app first frame is committed |
| MediaApp | 26 | tile lane never sends `sltRequestShowZoneMedia(n,n)`; root frame only |
| SettingsApp | 21 | root panel only; subpage edges are native |
| DriveApplication (Multidrive plugin) | 20 | tile lane never sends `sltShowDriveScreen(n)`; only the app first frame is committed |
| InternetApplication (Connectivity plugin) | 20 | edge not resolvable from QML; needs a runtime HMI trace |
| InternetApplication | 18 | edge not resolvable from QML; needs a runtime HMI trace |
| HMIInternalApplication | 15 | service-driven (status line, NSM, keyboard) |
| HMIInternalApplication (system popups) | 8 | service-driven (status line, NSM, keyboard) |
| InternetApplication (Onstar plugin) | 5 | edge not resolvable from QML; needs a runtime HMI trace |
| InternetApplication (ATB plugin) | 3 | edge not resolvable from QML; needs a runtime HMI trace |
| InternetApplication (ConnectionManager plugin) | 2 | edge not resolvable from QML; needs a runtime HMI trace |
| InternetApplication (USBManager plugin) | 2 | edge not resolvable from QML; needs a runtime HMI trace |
| InternetApplication (TM service plugin) | 1 | edge not resolvable from QML; needs a runtime HMI trace |

## 3. Gap list — the blocker per screen

The full per-screen list is `tools/screen_audit.json` (field `blocker`). The compact form below is one line per distinct blocker, with the rows it unblocks:

| Gap | Rows | Blocker | Examples |
|---|---:|---|---|
| `framebuffer` | 109 | no stream port for the owning process; add an app port to nac_tile_router.PORTS/nac-tile-apps.sh and a launcher | `INTERNET_0033SkinLogic.qml`, `INTERNET_0034SkinLogic.qml`, `INTERNET_0036SkinLogic.qml` +106 |
| `service_owner` | 271 | no committed lane started this process; first prove it starts and owns its bus name | `CONNECT_0073SkinLogic.qml`, `CONNECT_0074SkinLogic.qml`, `CONNECT_0075SkinLogic.qml` +268 |
| `map_dataset` | 117 | own com.ovip.NavigationApplicationService.INavigation and org.genivi.navigationcore.MapMatchedPosition before launch, then supply an owner NDS dataset (evidence/nav-rct-9) | `NAVIGATION_0001SkinLogic.qml`, `NAVIGATION_0002SkinLogic.qml`, `NAVIGATION_0003SkinLogic.qml` +114 |
| `subpage_navigation` | 2 | reviewed click coordinates for the parent control (manifest status=reviewed_coordinates + item_bounds) | `SETTINGS_0006SkinLogic.qml`, `SETTINGS_0014SkinLogic.qml` |
| `screen_data` | 1 | data plugin is data-only and allowed; no pixels involved | `DRIVE_0001SkinLogic.qml` |

Rows with **no** static blocker (first frame already committed, HOME and data still unproven): `INTERNET_0005SkinLogic.qml`, `PHONE_0004SkinLogic.qml`, `MEDIA_0001SkinLogic.qml`, `SETTINGS_0003SkinLogic.qml`, `MenuPopup_GeneralMenuLogic.qml`. They stay `no-claim` until `six_tile_witness.py` reports `home_proof=guest-hmi-carousel-show`.

## 4. Runtime matrix mapping

Each screen also names the grouped `tools/full_os_witness.py` row it feeds, so a grouped PASS can be traced to its members:

| Matrix row | Rows |
|---|---:|
| `nav` | 117 |
| `nav_map` | 117 |
| `drive` | 81 |
| `phone` | 72 |
| `phone_states` | 72 |
| `apps` | 58 |
| `apps_online` | 58 |
| `media` | 27 |
| `media_tabs` | 27 |
| `climate` | 24 |
| `settings` | 24 |
| `settings_subpages` | 24 |
| `carousel` | 15 |
| `shutdown` | 15 |
| `statusline` | 15 |
| `popup` | 8 |

Lanes with no matrix row are listed in the JSON with `matrix_rows: []`; they are outside the current 1:1 matrix by design.

## 5. Running this tour in a multi-slot window

The owner allows up to three concurrent QEMUs (2026-11-29). The tour harness picks its ports from the slot the gate assigns, through `tools/qemu_slots.py`, so a slot-2/3 run cannot collide with slot 1:

| Slot | HMI | Tile apps | Window |
|---:|---:|---|---|
| 1 | 5555 | 5556..5561 | +0 |
| 2 | 5655 | 5656..5661 | +100 |
| 3 | 5755 | 5756..5761 | +200 |

Every lane resolves its ports through `tools/qemu_slots.py`: `six_tile_witness.py`, `climate_witness.py`, `instant_boot.py`, `w1_app_lab.py` and `run-real.sh`. Precedence is uniform -- an explicit argument (`SIX_PORTS`, `CLIMATE_HMI_PORT`/`CLIMATE_PORT`, `IB_PORTS`, `W1_PORT`/`W1_PORTS`, `NAC_RT_STREAM_PARK_PORT`) wins, then `NAC_QEMU_SLOT`, then `NAC_QEMU_SLOT_PREF`, then the historic 5555 base. `emulator-rt/guest/nac-tile-apps.sh` derives its dial ports from `NAC_TILE_PORT_BASE`, so the guest and host agree. Use `NAC_RT_SMP=1` while three guests share the host.

**Probe port:** the instant-boot park/release probe sits at `base+50` (5605/5705/5805), inside the lane's own window. A `+100` offset would land exactly on the next slot's HMI port, which is why `qemu_rt3.PARK_PROBE_OFFSET` and `qemu_slots.PARK_PROBE_OFFSET` are both 50 and a test keeps them equal.

```sh
# one route, slot pinned by the gate (the gate exports NAC_QEMU_SLOT)
NAC_QEMU_SLOTS=3 sh tools/qemu_gate.sh env SIX_TILES=media \
  SIX_EVIDENCE=evidence/screen-tour-media-slot<slot> \
  PYTHONDONTWRITEBYTECODE=1 NAC_RT_SMP=1 \
  python3 -u tools/screen_tour_witness.py --run \
  --screen MEDIA_0001SkinLogic.qml --evidence evidence/screen-tour-media-slot<slot>
```

## 6. Static verification

```sh
python3 tools/screen_audit.py --check                  # audit/JSON in sync
python3 -m unittest tests.test_screen_audit -v         # manifest + order pin
python3 -m unittest tests.test_qemu_slots -v           # per-slot ports
python3 -m unittest discover -s tools -p test_screen_tour.py   # tour manifest
```

`vehicle_tested=false`, `installable=false`, QEMU untouched.
