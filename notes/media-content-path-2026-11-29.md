# Media content path — where the list actually comes from (2026-11-29)

**Lane:** `zeron/fleet2-media` · **Scope:** static pins only (this file makes no
runtime claim). `vehicle_tested=false`, `installable=false`.

## 0. What changed

The earlier plan assumed the Media list is fetched over D-Bus from
`com.contiautomotive.Multimedia` (`IMediaServices`). Disassembly says that is
only **half** the boundary, and not the half that fills the list:

| layer | transport | serves |
|---|---|---|
| `com.contiautomotive.Multimedia.{Manager,Playback,...}` | system D-Bus | device list, playback control/state, playlists |
| **CAS track database** (`MMS_DB_*` → `libcas-mms.so`) | **in-process** | **the track list MEDIA_0008 renders** |

## 1. The pins

`libAfwMediaAppFrameworkService.so` imports (undefined, resolved in-process):

```
U MMS_DB_open_database          U MMS_DB_query
U MMS_DB_get_num_tracks         U MMS_DB_attach_database
U MMS_DB_close_database         U MMS_DB_create_unicode_collation
U MMS_DB_is_using_clean_metadata...
```

Those symbols are **defined by `usr/lib/libcas-mms.so`** (15 `MMS_DBs_get_*`
exports). The framework lib is the only other holder of `MMSCasController`
(73 symbols) and it opens the DB with `%s/%s.db`
(`MMSCasController::initialize(QString)`).

The app side agrees: `libMediaAppLogic.so.1.0.0` defines
`ServiceAdapt::MMSCasAdapter` itself and browses through it —
`DALocalBrowseByAlbums/ByArtist/ByGenres/ByFiles/ByComposer/BySearch` all call
`m_pMMSCasAdapter->browseDevice*`, not a D-Bus proxy. Its only D-Bus content
call is for **user playlists** (`browseDeviceGetUserPlaylists`).

## 2. Consequence for the provider task

A mock that owns `com.contiautomotive.Multimedia` can prove the **device list**
and the **control/state** members, but cannot by itself produce MEDIA_0008
track rows: those are read from a local CAS database file that the app opens.

So "Media content through the stock service path" splits into two honest
claims, and they must not be conflated in evidence:

1. **Device/source row populated from the provider** — provable with the D-Bus
   mock (`Manager.ListDevices`). Ambient claim, small pixels.
2. **Track rows populated** — requires the CAS database to contain tracks.
   That is a *data file* problem, not a D-Bus problem.

## 3. Verified reply shapes (for the D-Bus half)

From `libAfwMediaAppFrameworkService.so` (proxy `setMetaTypes`) and `mms`
(format strings). Interfaces are compile-time constants;
`.Plugin.Tracklist` is mms-internal and is **not** called by the framework.

| member | iface | in-sig | out |
|---|---|---|---|
| ListDevices | .Manager | `i` | `QList<SDevice>` |
| ListTrackLists | .Playback | `si` | `a(sta)` = `TTrackListArray` |
| ListTrackListsEx | .Playback | — | `a(sta)` |
| GetTrackListInfo | .Playback | `sius` | `STrackList` = `(sta)` |
| GetTrackList | .Playback | `sius` | `QString` (not an ID array) |
| GetNumTracks | .Playback | `sius` | `int` |
| GetPlaybackStatus | .Playback | `si` | `SPlaybackStatus` = `(iiiiiii)` |
| GetPosition | .Playback | `s` | `QString` |
| GetMetadata | .Playback | `siivt` | `a(sv)` = `QList<SFieldValue>` |
| Play/Pause/Stop/NextTrack/PrevTrack | .Playback | `si` | void |

Struct wire forms: `STrackList=(sta)`, `SFieldValue=(sv)`,
`SDevice=(ssssiu)` (four separate strings), `SPlaybackStatus=(iiiiiii)`.

UNPROVEN: `MmsFileItf` signatures (no bodies survive); `TIDArray` element type;
`SArtwork` layout; the `ListDevices` request enum's accepted range.

## 4. Next discriminating observation

One gated boot, provider mode `mock`: capture
`NAC_MMS_MOCK_CALL` for `ListDevices` and see whether the app renders a source
row, and whether it then asks the provider for anything list-related. Either
outcome is informative:

* rows appear → claim 1 proven, mock's device reply is right.
* no rows → the app needs the CAS db, and the next step is a *data* fixture
  (a jukebox tree + db), never a UI change.

## 5. Run log

**2026-11-29 / 2026-11-30 overnight — no run.** Slot 1 was granted and then
held behind DATA → HOME → climate; the owner went to sleep before GO reached
this lane. **Nothing was booted and no evidence exists for this lane.** The
whole file above is static pins only, so every statement here stays
`no-claim` at the runtime level.

Prepared and pushed at that point:

* provider answers `Introspect` + `Manager.ListDevices` with the pinned
  `a(ssssiu)` `SDevice` struct; all other members are recorded as
  `NAC_MMS_MOCK_UNHANDLED` so the contract is measured, not guessed;
* the witness derives its ports from `tools/qemu_slots.py`, sets
  `NAC_RT_STREAM_PARK=0` and `NAC_RT_SMP=1`;
* 53 offline tests green, including three that pin the CAS boundary in §1.

Morning command (slot is assigned by the gate):

```sh
NAC_QEMU_SLOTS=3 sh tools/qemu_gate.sh \
  NAC_MMS_MODE=mock NAC_MMS_MOCK_DEVICE=USBMassStorage \
  python3 -u tools/mms_provider_witness.py \
    --out evidence/media-provider-2026-11-30/run1 --secs 900
```

Expected honest outcome: the device/source row plus the member call list, or a
`no-show` with the app log. Track rows are NOT expected from a D-Bus provider —
if the list stays empty, the next step is a CAS/jukebox *data* fixture, which
is a different task from a mock.

