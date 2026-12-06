# Media content from the staged CAS fixture — run1 (2026-12-06) — NO-CLAIM

**Branch/worktree:** `zeron/orch-media-content` / `orch-media-content`
**Baseline:** AFW-native startup variant A (`NAC_RT_AFW_NATIVE=1`), light guest
(`NAC_RT_MEM=512M`, `NAC_RT_SMP=1`), one gated boot on slot 2.
**Honesty:** `vehicle_tested=false`, `installable=false`; QEMU `snapshot=on`;
no firmware/QML/shipped byte, board file or research artefact was edited.
**Budget:** exactly one gated media boot (this directory). The run is recorded
as a no-claim, not as a pass.

## Verdict by target leg

| Target leg | Result | Evidence in this directory |
|---|---|---|
| Real Media open frame | **PASS for this boot** | `01-media-open.png` 1920x720, 10,712 content px, raw-RGB sha `d08c0b30…`, stream `media` sequence 12 |
| Staged CAS fixture present before launch | **PASS** | `console-final-end.log:796`: `NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db rows=7 sha256=3d22fde6…`; `NAC_TILE_CAS_SEED tile=media preload=1 db=/var/lib/mms/jukebox.db` |
| Provider announces the fixture device | **PASS** | 41 `NAC_MMS_MOCK_CALL` / 41 replies in the final console; `NAC_MMS_MOCK_SIGNAL` ×78, type `2049` = `0x801`; app-side `NAC_DBUS_CALL …Multimedia.Manager method=ListDevices` ×28 |
| App opens `/var/lib/mms/jukebox.db` | **NO-CLAIM** | zero `NAC_CAS_SEED open_req=` and zero `NAC_STAT_SPY open path=/var/lib/mms/…` lines |
| Media content region renders fixture rows | **NO-CLAIM** | `01-media-open.png`, `01-media-loaded.png` (seq 15) and `01-media-sources.png` (seq 14) all have the **same** raw-RGB sha `d08c0b30…`; the frame is the empty primary Media screen (`-` track placeholder, `Sort: Artist`) |
| SOURCES redraw | **NO-CLAIM** | direct app-stream click delivered at (1490,672), but no frame change and no new D-Bus call from the source button |

The run is **not** a pass for the target. The fixture staging and provider legs
are proven; the in-process CAS open and the row pixels are not.

## 1. What was fixed before the run

Two defects from media2-run1 were corrected and are recorded in commit
`971f4d2a`:

1. **Provider device type.** media2-run1 sent `SDevice` type `0`. The shipped
   `CMMSManagerAdapter::isDeviceMediaCompatibleAndEnabledByCoding` rejects type
   0 before a source can be selected (accepted `_mms_device_type` values:
   `0x203..0x205`, `0x401`, `0x402`, `0x405`, `0x406`, `0x801`; the accepted
   list is visible in `libMediaAppLogic.so.1.0.0` at `0x37d537f0`). The fixture
   provider now uses `0x801` (`MediaTypes.DeviceType_USB_MTP` after
   `convertMediaType`) and logs `NAC_MMS_MOCK_FIXTURE key=device_type`.
   It also announces `DeviceConnected` / `DeviceReady` /
   `ActiveDeviceChanged` every 5 s for up to 10 minutes, so the app's proxies
   attach inside the announcement window instead of after the first minute.
2. **SOURCES click routing.** The old witness used the generic viewer route,
   which subtracts the 320 px content origin (`x=1490` → `x=1170`) for a
   1920-wide Media surface. The witness now sends the SOURCES click directly to
   the `media` stream in its own 1920x720 frame coordinates.

## 2. Why the app did **not** open the CAS DB at launch

The launch screen is the **primary Media screen**; it does not create a CAS
browse context. Static pins (unchanged, `notes/re/media-data-path-2026-12-04.md`):

* the rows are read in-process by `libcas-mms.so` through `MMSCasController`;
* `MMSCasController::openDb` is reached from the `DALocalBrowseBy*` list
  contexts via `ServiceAdapt::MMSCasAdapter`, not from the primary screen;
* the primary screen only asks the D-Bus provider for device/source state.

This run confirms that split at runtime:

* the provider answered **28** app-side `ListDevices` calls and announced the
  fixture device with the accepted type `0x801`;
* the fixture was at `/var/lib/mms/jukebox.db` before `MediaApp` started;
* nevertheless **no** `MMS_DB_open_database` interposer line and **no**
  `/var/lib/mms` open from the stat spy appeared.

So "the app does not open the DB at launch" is not a missing file or a wrong
path in this boot. The app never reached a list/browse context. The first
necessary observation for a row claim is therefore a real `NAC_CAS_SEED
open_req=/var/lib/mms/jukebox.db` (or the stat-spy open), not a frame with a
file on disk.

## 3. Why SOURCES did not redraw

The click reached the app's own surface. The final console contains the exact
three injected events at the corrected coordinate:

```
NAC_RT_INJECT type=0 x=1490 y=672 win=0x2100ee0 via=focus buttons=0 vis=1 exp=1
NAC_RT_INJECT type=1 x=1490 y=672 win=0x2100ee0 via=focus buttons=1 vis=1 exp=1
NAC_RT_INJECT type=2 x=1490 y=672 win=0x2100ee0 via=focus buttons=0 vis=1 exp=1
```

The window was visible and exposed, and the coordinate is the one the captured
frame shows for the SOURCES label. The frame still did not change, and the app
made **no** new D-Bus call after the click (the `NAC_DBUS_CALL` stream after the
click is still only `ListDevices`). That isolates the failure below the host
transport:

* the bridge delivers this as a raw `QWindowSystemInterface::handleMouseEvent`
  (`nac_stream_bridge.c:2292`);
* the same bridge documents that the shipped `BaseScreen` base class
  **consumes raw window mouse input by design** and that the vehicle drives
  screens through the focus/activate channel
  (`nac_stream_bridge.c:2293-2300`, used by the proven carousel path);
* on this build the primary `BaseScreen` takes the raw event before the QML
  `LabelButton.onClicked` handler, so `media_3001_Button_Source` never runs.

The coordinate transform was therefore fixed but is **not sufficient**: raw
mouse injection into this shipped screen does not activate QML buttons. The
next observation must use the stock focus/activate path for the app surface
(`BaseScreen::setFocusIndex` + `activateCurrentFocusItem`, or a QML-level
`QQuickMouseEvent`), not another raw `handleMouseEvent` retry. That path is
already used for the carousel tiles and is the honest vehicle-input analogue.

## 4. Evidence details

Provider fixture identity and callback sample:

```
NAC_MMS_MOCK_FIXTURE key=device value=jukebox
NAC_MMS_MOCK_FIXTURE key=device_type value=0x801
NAC_MMS_MOCK_FIXTURE key=active_device value=1
NAC_MMS_MOCK_SIGNAL member=DeviceConnected device=jukebox type=2049
NAC_MMS_MOCK_SIGNAL member=DeviceReady device=jukebox type=2049
NAC_MMS_MOCK_SIGNAL member=ActiveDeviceChanged device=jukebox type=2049 \
  uuid=jukebox path=/media/datastore_rw/jukebox
NAC_MMS_MOCK_CALL n=… member=ListDevices sig=i
NAC_MMS_MOCK_REPLY n=… member=ListDevices devices=1 sig=a(ssssiu)
```

Fixtures are data only: the SQLite device DB uses schema version 1, audio
`class=0x100`, `audio_combine_view` and the clean variant, 7 rows. The shipped
`libcas-mms.so` remains the only row producer; no row reader or QML is
replaced.

Frame provenance:

| capture | sequence | raw-RGB sha256 |
|---|---|---|
| `01-media-open.png` | 12 | `d08c0b304488fa7ebf230fb58065aab7beb70d19f3a6e1aac3956a65b0f64a5c` |
| `01-media-sources.png` | 14 | `d08c0b304488fa7ebf230fb58065aab7beb70d19f3a6e1aac3956a65b0f64a5c` |
| `01-media-loaded.png` | 15 | `d08c0b304488fa7ebf230fb58065aab7beb70d19f3a6e1aac3956a65b0f64a5c` |

`summary.json` records the empty CAS lists (`cas_opens=[]`,
`cas_seed_opens=[]`) and `frame == frame_sources == frame_loaded`. Its
`provider_calls`/`provider_signals` arrays are empty because the witness
sampled the app log before the final provider block; the final console (this
directory) contains the 41 calls/replies and 78 signals, so the absence in the
JSON is a witness sampling limitation, not a provider failure. The branch's
witness now re-samples the final console in `finish`; this run predates that
correction and its JSON is left exactly as written.

`vehicle_tested=false`; `installable=false`; nothing was flashed or written
outside the QEMU snapshot overlay.
