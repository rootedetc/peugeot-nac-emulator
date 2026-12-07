# Media mock contract — the real data path, and the exact injection points (2026-12-07)

**Lane:** G5/D5 media · worktree `fleet-re-media` · branch `zeron/fleet-re-media`
· **scope: offline static RE + fixture design. No QEMU was run, no build was
made, no runtime claim is made in this file.** `vehicle_tested=false`,
`installable=false`, `installability_verified=false`.

**Supersedes / corrects:** `notes/re/media-data-path-2026-12-04.md` §2.3 and
`notes/re/media-cas-seed-2026-12-06.md` §2 object-slot mapping, and
`notes/media-content-path-2026-11-29.md` on where a mock may inject.
**Extends:** `notes/re/mms-playback-fixture-2026-12-06.md` (playback struct),
`notes/media-content-path-2026-11-29.md` §3 (reply shapes).

Firmware root for every pin (read-only, never written):
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`.

---

## 0. Verdict — the contract in one page

| question | answer (evidence in §1–§5) |
|---|---|
| What fills the **Media track rows**? | A **SQLite CAS database** read **in-process** by `MediaApp` via `libAfwMediaAppFrameworkService.so` → `libcas-mms.so`. **Not** D-Bus. `MMSCasController::openDb` formats `%s/%s.db` and calls `MMS_DB_open_database`. |
| What fills the **source/device row**? | System D-Bus `com.contiautomotive.Multimedia.Manager.ListDevices(int) → a(ssssiu)`. Proven working at runtime (28 app calls in run1). |
| What carries **playback state**? | System D-Bus `com.contiautomotive.Multimedia.Playback`; `GetPlaybackStatus(QString,int) → SPlaybackStatus = (iiiiiii)`; signal `PlaybackStatusChange(QString,int,SPlaybackStatus)`. |
| Is **PCL/RCT** in the row path? | **No.** `pclInitLibrary("ovip-sys-media-app",0)` holds remembered device/last-source/play-mode only (§5.4). Seeding RCT cannot produce a track row. |
| Is **null audio** a mock we must write? | **No — already stock.** `/etc/pulse/default.pa` loads `module-null-sink` and runs `set-default-sink null`; `/etc/mms.conf` has `audio_dev_type=pulse`. Nothing to fake. |
| **Where must a guest mock inject?** | (a) own `com.contiautomotive.Multimedia` and answer `Manager.ListDevices`; (b) put a real schema-v1 SQLite DB at `/var/lib/mms/<device>.db`; (c) answer `Playback.*`. Three points, all below the app, none drawing UI. |
| **What blocks rows today?** | The CAS open is **not reachable at launch** in this image: no caller of `openDb` exists statically in any Media binary, and run1 shows zero CAS opens with the provider working. **The open trigger is the open discriminator, not the fixture.** |

**The single most important result of this package is a correction plus a
negative:** the earlier vtable mapping was wrong (the app does *not* call
`initializeVariant` at slot 0x100), and in this build set there is **no static
call path to `MMSCasController::openDb` at all**. A fixture that is perfect on
disk still cannot produce rows until a runtime trigger reaches the open. §6
states the one observation that decides whether that trigger exists.

---

## 1. Pinned artifacts (SHA-256 re-verified in this worktree)

```text
$ shasum -a 256 firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/...
```

| role | path in rootfs | SHA-256 |
|---|---|---|
| in-process AppFwk plugin (CAS + MMS proxies) | `usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so` | `8407816c2be8c67a25e6accee93bf69c8025aa6617e66c11272c5e45e1614c98` |
| CAS reader library (defines `MMS_DB*`) | `usr/lib/libcas-mms.so` | `4eddc071cf16a874cfe40268dd1cec00a42feddb6197e6299fb3697e21c19582` |
| CAS schema/writer plugin (holds the DDL) | `usr/lib/libcas-mms-plugin.so` | `93900ddf93a3cb674ac02f23fd2e44882c99dc4aa7945bb6b0d89555f0492f76` |
| Media app logic (adapters, PCL, list contexts) | `usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0` | `6a6a19095602a1960e8f9acdda37f3da408d01acd531e0a87a879a40483019d2` |
| Media app shell | `usr/bin/ovip/Media/MediaApp` | `3d08586365342a369bf098aaaa15ad74374bae77e43280906c539accb70e98a5` |
| MMS service / normal DB writer | `usr/bin/mms` | `6fc6c39f1369058c36814db4620cd31bc3bbc490ad2610de0ce407e953f54a76` |
| MMS config | `etc/mms.conf` | `45de17faa7b9064dfec6e5b2900b0d586bb3683171a096532998f52026d718dc` |
| AudioManager service binary | `usr/bin/AudioManager` | `93b4915e4f134a3050d4cbfa23bed1d720813072983274c57c22e89f0ec74306` |
| PulseAudio default config | `etc/pulse/default.pa` | (text; see §4.5) |

All seven SHA-256 values above were re-computed locally and match the values
already recorded in `media-data-path-2026-12-04.md` / `media-cas-seed-2026-12-06.md`
— no artifact drifted.

**Address convention.** `libAfw…so` PT_LOAD base is **0x37c00000** for the
`.text`/`.rodata` window (`file offset = vaddr − 0x37c00000`).
`libcas-mms.so` base is **0x37ac0000**; `libMediaAppLogic.so` **0x37b60000** for
the `.dynsym`/`.text` window (`vcaddr − 0x37b60000`). All addresses below are
virtual addresses in the exact files above (ARM32, stripped; names from
`.dynsym`). REA native disassemblers are unavailable on this host (no Ghidra/IDA
provider), so bodies were read with `/usr/bin/objdump` and the repo's
`tools/armdis.py` / `tools/find_plt_callers.py`; export/import/relocation tables
came from REA `inspect_native_exports` and a direct ELF32 `.dynsym`/`.rel.dyn` read.

---

## 2. Correction: the `MMSCasController` object layout (previous note was wrong)

`_ZTVN13CasController16MMSCasControllerE` lives at **`.data.rel.ro` vaddr
0x37cbbfa8**. Every slot is an `R_ARM_RELATIVE` (reloc type 2) word, and the
in-place addend stored in the slot **is the absolute target address** (verified
against `.rel.dyn`: slot +0x008 holds `0x37c8176c` = `IMMSCas::qt_metacast`, slot
+0x100 holds `0x37c32094` = `closeDb`, +0x104 `0x37c315ac` = `setCleanMetadata`,
+0x108 `0x37c318a8` = `initializeVariant`, +0x10c `0x37c31784` = `openDbAllowed`).
The tail of the table is:

| slot | target | symbol | what it is |
|---|---|---|---|
| `vt+0x0f8` | `0x37c3b9f0` | `MMSCasController::searchDeviceForArtistCategory` | row query |
| `vt+0x0fc` | `0x37c3c074` | `MMSCasController::validateIds` | row query |
| **`vt+0x100`** | **`0x37c32094`** | **`MMSCasController::closeDb(const QString&)`** | closes the device handle |
| **`vt+0x104`** | **`0x37c315ac`** | **`MMSCasController::setCleanMetadata(const QString&, bool)`** | sets the clean-metadata flag |
| **`vt+0x108`** | **`0x37c318a8`** | **`MMSCasController::initializeVariant(const QString&)`** | variant (thread/device) init |
| **`vt+0x10c`** | **`0x37c31784`** | **`MMSCasController::openDbAllowed(bool)`** | sets `*(u8*)(this+0x24)` |

`vt+0x00`..`vt+0x10` are the Qt meta-object prefix (`QObject`-derived
`IMMSCas`, confirmed by `IMMSCas::qt_metacast` @ `0x37c8176c` and
`IMMSCas::qt_metacall` @ `0x37c81888`).

**Why the earlier note was wrong:** it said "`IMMSCas` vtable slots 0x100/0x104"
call `initializeVariant`/`openDbAllowed` from `libMediaAppLogic`. The app-side
call is `MMSCasAdapter::initializeVariantCas` @ `0x37d3dd38`, and it loads
**`[r12,#0x100]`** (`0x37d3dd5c`) and calls it with the device `QString`. Under
the corrected map, slot 0x100 is **`closeDb`**, not `initializeVariant`.
`openDbAllowed` is at 0x37d3dd8c and loads **`[r12,#0x104]`** = `setCleanMetadata`.
So the two app functions named "initialize/open" actually call
**closeDb** and **setCleanMetadata** — the names in the app layer do not
describe the Afw slot they hit. That mismatch is itself the reason the open was
never proven: nothing in the image calls the slot that opens the DB.

`openDb` itself, `0x37c32b48`, **has no precondition gate**: it reads
`MMS_CONF_get_param("mms_rw_dir")` (`0x37c32c60`; the literal resolves to the
string `mms_rw_dir` at file offset `0x873c4`), formats `"%s/%s.db"` (file offset
`0x87440`), calls `MMS_DB_open_database` at **`0x37c32e58`** inside a **3-retry
loop** (`mov r4,#0` … `add r4,#1; cmp r4,#2; …bls` at `0x37c32e30`–`0x37c32e50`),
then `MMS_DB_attach_database` (`0x37c32e84`) and
`MMS_DB_create_unicode_collation` (`0x37c32fe0`).

---

## 3. Is `openDb` reachable? (the negative result that shapes the contract)

Three independent scans, all in the exact files of §1:

1. **Direct PLT callers.** `tools/find_plt_callers.py` reports **0 direct call
   sites** for `MMSCasController::openDb` and **0** for
   `MMSCasController::initialize` in `libAfw…so` (their GOT slots
   `0x37cbd550` / `0x37cbd164` and PLT stubs `0x37c2c6ec` / `0x37c2bb28` exist
   only for the `-fPIC` GOT/PLT pair, not for a call).
2. **Literal addresses.** No instruction in `libAfw…so` references `0x37c32b48`
   or `0x37c3377c` as a literal, so nothing builds a function pointer to them
   inside the library.
3. **Virtual calls.** No `ldr rd,[rn,#imm]` with `imm ∈ {0x100, 0x104, 0x108,
   0x10c}` and `rn ∉ {sp, pc}` exists anywhere in `libAfw…so` `.text` (the only
   slots that section uses in the 0x90–0x200 range are `0x128`–`0x144`). So the
   controller never invokes `closeDb`/`setCleanMetadata`/`initializeVariant`/
   `openDbAllowed` on itself.

App side, same three scans over the whole Media binary set
(`libMediaAppLogic`, `libMediaHMILib`, `MediaApp`):

4. **No `BL`** to `MMSCasAdapter::initializeVariantCas` (`0x37d3dd38`) or
   `openDbAllowed` (`0x37d3dd8c`) — 0 hits for both in every binary.
5. **No virtual call** through their own `MMSCasAdapter` vtable slots
   (`_ZTVN12ServiceAdapt13MMSCasAdapterE` @ `0x37fbab10`; the two functions sit
   at `0x37fbac3c` / `0x37fbac40`): no `[rn,#0x12c]` / `[rn,#0x130]` on a
   register other than `sp` appears in the app library.
6. `libMediaAppLogic` imports **nothing** from CAS: `objdump -T … | grep MMS` is
   empty on the undefined set. The app reaches `libcas-mms.so` only through the
   in-process Afw plugin.

**Observation (static, certain for these SHAs):** in this build set there is
**no statically discoverable call path** from `MediaApp` to
`MMSCasController::openDb`. `MediaApp` does not even name the plugin:
`strings` finds no `MediaAppFrameworkService` / `libcas-mms` /
`MMSCasController` / `DALocalBrowseBy` in the shell — it is reached through
`libAfwServiceMgt.so.1` and `libMediaAppLogic`'s
`ServiceAdapter::loadMediaServices` (`0x37d65e64` →
`QServiceManager::loadInterface` @ `0x37d65f50`), which the prior notes pinned.

**Inference (not proof):** the open is intended to happen when a *source is
selected*, on a code path driven by a state machine
(`CMediaSourceImpl::setStatus`, `AppletOverlordExecuter::getPossibleSourcesForDevType`)
that only runs after a real device-select, and that in this image the select is
never delivered because the only device the app ever sees is the mock's.

**Runtime corroboration (prior lane, not re-run here).**
`evidence/media-content-2026-12-06/run1` (`zeron/orch-media-content`) recorded,
with the fixture staged at `/var/lib/mms/jukebox.db` *before* launch and the
provider answering:

```text
NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db rows=7 sha256=3d22fde6…
NAC_TILE_CAS_SEED tile=media preload=1 db=/var/lib/mms/jukebox.db
NAC_DBUS_CALL svc=com.contiautomotive.Multimedia … method=ListDevices   ×28
NAC_MMS_MOCK_REPLY … member=ListDevices devices=1 sig=a(ssssiu)         ×41
NAC_MMS_MOCK_SIGNAL member=ActiveDeviceChanged device=jukebox type=2049 ×26
```

and **zero** `NAC_CAS_SEED open_req=` lines and **zero** `NAC_STAT_SPY open
path=/var/lib/mms/…` lines. The three captures (`open` seq 12, `sources` seq 14,
`loaded` seq 15) are byte-identical (`d08c0b30…`). A raw mouse click at the
SOURCES label reached the app stream but produced no redraw and no new D-Bus
call, because the shipped `BaseScreen` consumes raw window mouse events and
needs the focus/activate channel.

**That run is a no-claim for rows, and the reason is static now: the open is
not called.** Nothing about the fixture was wrong.

---

## 4. The contract, part by part

### 4.1 Source/device row — system D-Bus (`com.contiautomotive.Multimedia`)

| item | value |
|---|---|
| bus | **system** |
| service | `com.contiautomotive.Multimedia` |
| object path | `/com/contiautomotive/Multimedia` |
| iface | `com.contiautomotive.Multimedia.Manager` |
| member | `ListDevices(int request)` → `a(ssssiu)` (array of `SDevice`) |

`SDevice` wire form is fixed by the shipped demarshaller
`com::contiautomotive::Multimedia::operator>>(QDBusArgument&, SDevice&)` @
`0x37c7af60` in `libAfw…so`: `beginStructure`, **4 × `QString`**, **1 × `int`**,
**1 × `uint`**, `endStructure`. Anything else is misparsed.

Field meanings (inferred from consumers, not encoded): string 1 = device id
(the app forwards it to CAS as `uuid`); int at struct offset 16 = device type,
passed to `CMMSManagerAdapter::isDeviceMediaCompatibleAndEnabledByCoding`
(`libMediaAppLogic` `0x37d53d88`). Accepted type set — from the existing
branch note, runtime-measured: `0x203..0x205`, `0x401`, `0x402`, `0x405`,
`0x406`, `0x801`; type `0` is rejected. Run1 used **`0x801`**
(`DeviceType_USB_MTP`) and the app accepted the device.

Signals the framework ctor connects: `DeviceConnected(s,i)`,
`DeviceDisconnected(s,i)`, `DeviceReady(s,i)`, `ActiveDeviceChanged(s,i,s,s)`.
The existing `libNacMmsMock` already announces all of these — that part of the
mock is **proven at runtime** and needs no change.

**What this boundary cannot do:** supply track rows. `ListTrackLists`,
`GetTrackList`, `GetNumTracks`, `GetMetadata` exist in `.Playback` but the
shipped local library does not call them for the local store — teaching the
mock to answer them would fake an interface the app does not use for rows and
would prove nothing.

### 4.2 Track rows — SQLite CAS at `/var/lib/mms/<device>.db`

**Path construction** (`MMSCasController::openDb` @ `0x37c32b48`):

```
mms_rw_dir = MMS_CONF_get_param("mms_rw_dir")     ; 0x37c32c60
path       = sprintf("%s/%s.db", mms_rw_dir, device)  ; "%s/%s.db" @ file 0x87440
MMS_DB_open_database(path, &db)                    ; 0x37c32e58, 3 retries
```

`/etc/mms.conf` `[MMS]`: `mms_rw_dir=/var/lib/mms`,
`jukebox_path=/media/datastore_rw/jukebox`,
`media_engine=cinemo`, `audio_dev_type=pulse`.
`/etc/tmpfiles.d/mms.conf` creates `/var/lib/mms` (0770, media:media) at boot;
the directory is not in the image. **Because the open uses `sqlite3_open_v2`
flags `6` (`READWRITE|CREATE`)** — `MMS_DB_open_database` @ `libcas-mms.so`
`0x37ac7018` — an *absent* file is silently created as an empty DB, so
"file exists" is never evidence that the reader ran; only the open marker is.

**File format the fixture must be:** a real SQLite 3 database, schema version
**1** (`db_scheme_version.version = 1`; version 2 is reserved for
`mms_settings.db`, pinned by `MMS_DB_check_database_version` @ `0x37ac7540`,
`mov r9,#1` @ `0x37ac7644`). DDL is in `libcas-mms-plugin.so` (strings at the
file offsets in the table below); **audio rows are `class = 0x100`** (pinned at
plugin `0x37b1bfe0`, `mov r1,#256` before
`MMS_DB_create_tracklist_view("all_audio_tracklist")`), video `0x200` @
`0x37b1c0c0`.

Minimal row-bearing schema (the shipped reader's own tables; built by
`tools/media_cas_fixture.py`, do not hand-write SQL):

```sql
CREATE TABLE db_scheme_version (version INTEGER,
                                created_date DATE default CURRENT_TIMESTAMP);
INSERT INTO db_scheme_version(version) VALUES (1);

CREATE TABLE directorys (directory_id INTEGER PRIMARY KEY, directory TEXT);
CREATE TABLE artists    (artist_id  INTEGER PRIMARY KEY, artist  TEXT);
CREATE TABLE albums     (album_id   INTEGER PRIMARY KEY, album   TEXT);
CREATE TABLE genres     (genre_id   INTEGER PRIMARY KEY, genre   TEXT);
CREATE TABLE composers  (composer_id INTEGER PRIMARY KEY, composer TEXT);
INSERT INTO directorys VALUES (1, '/media/datastore_rw/jukebox');
INSERT INTO artists   VALUES (1, 'Fixture Artist');
INSERT INTO albums    VALUES (1, 'Fixture Album');
INSERT INTO genres    VALUES (1, 'Fixture Genre');
INSERT INTO composers VALUES (1, 'Fixture Composer');

CREATE TABLE basic_track_data (track_id INTEGER PRIMARY KEY, filename TEXT,
                               directory_id INTEGER, class INTEGER, flags INTEGER);
CREATE TABLE audio_data (track_id INTEGER PRIMARY KEY, title TEXT,
    artist_id INTEGER, album_id INTEGER, genre_id INTEGER, composer_id INTEGER,
    year TEXT, album_art_id INTEGER, track_number INTEGER, disc_number INTEGER,
    track_duration INTEGER, size INTEGER, subtype INTEGER,
    resolution_width INTEGER, resolution_height INTEGER,
    aspect_x INTEGER, aspect_y INTEGER,
    FOREIGN KEY(track_id) REFERENCES basic_track_data(track_id) ON DELETE CASCADE);

CREATE VIEW audio_combine_view AS
  SELECT basic_track_data.track_id AS track_id, filename,
         basic_track_data.directory_id AS directory_id, class, flags, directory,
         title, audio_data.artist_id AS artist_id, artist,
         audio_data.album_id AS album_id, album,
         audio_data.genre_id AS genre_id, genre,
         audio_data.composer_id AS composer_id, composer,
         year, album_art_id, track_number, disc_number, track_duration, size,
         subtype, resolution_width, resolution_height, aspect_x, aspect_y
  FROM basic_track_data NATURAL JOIN audio_data NATURAL JOIN directorys
       NATURAL JOIN artists NATURAL JOIN albums NATURAL JOIN genres
       NATURAL JOIN composers;

-- one row per visible entry; class 0x100 = audio
INSERT INTO basic_track_data VALUES (1,'01-fixture-track.mp3',1,256,0);
INSERT INTO audio_data VALUES
  (1,'Fixture Track One',1,1,1,1,'2026',0,1,1,215,0,0,0,0,0,0);

CREATE TABLE tracklist_listing (id INTEGER PRIMARY KEY, table_name TEXT,
                                tracklist_label TEXT, tracklist_id INTEGER,
                                class INTEGER);
CREATE VIEW all_audio_tracklist AS
  SELECT 1 AS idx, track_id FROM basic_track_data
  WHERE class & 256 ORDER BY LOWER(filename);
```

**Clean-vs-basic metadata is NOT a property of the DB.** This corrects the
open question in `media-cas-seed-2026-12-06.md` §0/§6-4.
`MMS_DB_is_using_clean_metadata` @ `libcas-mms.so` `0x37ac5940` reads a
**process-global flag in `.bss`** (`0x37ade720+…`), set only by
`MMS_DB_use_clean_metadata[_ex]`. A fixture cannot "choose" the mode by adding
or omitting `clean_*` tables; the mode is whatever the running process set. The
practical consequence for the fixture: **build both** the basic and the
`clean_*` tables/views (the `tools/media_cas_fixture.py` builder already emits
both) so the row set is identical in either mode, and record which mode the run
reports.

**Writer coexistence.** `/usr/bin/mms` (`libcas-mms-plugin.so`) is the normal
writer and owns `com.contiautomotive.Multimedia` when running. `mms.service` is
`WantedBy=unfocussed.target` (not `multi-user`), and
`mms-device-monitor.service` is masked in `emulator-rt/guest/stock-overlay/mask.list`;
so in this lane the writer is normally not the name owner and the mock gets it.
The mock must stand down if it loses the name (`NAC_MMS_MOCK_NAME_BUSY`) — it
already does, and that guard is the honesty limit: a run where the real `mms`
owns the bus is a *different* experiment (branch "a": stock writer indexes a
staged jukebox tree), not the mock contract.

### 4.3 Playback state — system D-Bus (`com.contiautomotive.Multimedia.Playback`)

| item | value |
|---|---|
| service / path | `com.contiautomotive.Multimedia` / `/com/contiautomotive/Multimedia` |
| iface | `com.contiautomotive.Multimedia.Playback` |
| read | `GetPlaybackStatus(QString device, int) → SPlaybackStatus` = **`(iiiiiii)`** |
| read | `GetCurrentTrack`, `GetPosition`, `GetMetadata(siivt)` |
| control | `Play`, `Pause`, `Stop`, `NextTrack`, `PrevTrack` (`si` → void) |
| signal | `PlaybackStatusChange(QString,int,SPlaybackStatus)` = `si(iiiiiii)` |

Field order of `(iiiiiii)` is **pinned, not guessed** (see
`mms-playback-fixture-2026-12-06.md` §2.2): `[state, random, repeat,
equalizer, scan, lastMode, unassigned]`. `state` codes come from the shipped
`MMS_PRINT_playback_state` @ `libcas-mms.so` `0x37ac4444` (table
`0x37ade3f0`): `0 ERROR, 1 PLAYING, 2 PAUSED, 3 STOPPED, 4 FASTFORWARD,
5 REWIND, 6 STILL, 7 TRACKEND`. `CMMSPlayerAdapter::playbackStatusResult`
(`libMediaAppLogic` `0x37d36bb0`) treats `{1,2,3,6,7}` as a valid state.
`libAfw…so` `MMSPlaybackController::GetPlaybackStatus` @ `0x37c6aa3c`;
`MMSManagerController::ListDevices` @ `0x37c551a0`.

Mock reply for the first observation: `[1,0,0,0,0,0,0]`. Secondary modes use
the shipped `0 = NOT SUPPORTED` code; the mock does not claim to implement
random/repeat/eq/scan.

### 4.4 Where a guest-side mock must inject (exactly three points)

| # | injection point | mechanism | what it proves | what it must NOT do |
|---|---|---|---|---|
| **M1** | `com.contiautomotive.Multimedia` name owner | guest preload `libNacMmsMock.so` requesting the name on the **system** bus before `MediaApp` starts | source/device row + playback state | must not emit rows; must not answer `ListTrackLists`/`GetTrackList` as if rows came from D-Bus |
| **M2** | `/var/lib/mms/<device>.db` | copy a real SQLite fixture there **before** `MediaApp` launches (guest hook, opt-in) | the shipped reader serves the rows | must not create/modify the DB *after* open; must not interpose the row functions (`MMS_DBs_get_track_info`, `browse_*`, `MMS_DB_get_num_tracks`) — those fake the reader |
| **M3** | `MMS_DB_open_database` | **observer only**: optional `LD_PRELOAD` that logs the requested path, and may redirect to the fixture | *whether and with which device id* the open happens | interposing it to *substitute* the reader is not part of the contract; the log line is the discriminator |

Everything else is stock and must stay stock: the pixels are drawn by
`MediaApp` + `libMediaHMILib` QML; the audio path is PulseAudio with the stock
null sink; nothing in the contract touches QML, `/etc`, shipped binaries, NAND,
eMMC or SWL.

**Knob plumbing that must exist for a runtime attempt** (already present on the
prior lanes, listed so a firmer lane does not re-discover it):

- `tools/qemu_rt3.py` must forward `NAC_TILE_MMS_MODE`, `NAC_TILE_MMS_PLAYBACK`,
  `NAC_MMS_MOCK_*`, `NAC_TILE_MEDIA_CAS`, `NAC_TILE_STAT_SPY` verbatim. A knob
  read in the guest but not forwarded is measured `off` (this cost run7/run8 and
  is pinned by `tests/test_mms_provider_contract.py::MediaModeIsForwardedToTheGuest`).
- `emulator-rt/guest/nac-tile-apps.sh` assembles the app `LD_PRELOAD`; a new
  preload must be opt-in and logged in `NAC_TILE_CAS_SEED` / `NAC_MMS_PROVIDER_ENV`.

### 4.5 Playback audio — already null, nothing to mock

- `/etc/pulse/default.pa`: `load-module module-null-sink` and
  `set-default-sink null`. The shipped default is a null sink.
- `/etc/mms.conf`: `audio_dev_type=pulse`; `media_engine=cinemo`.
- `media-audiomanager.service`: `Type=dbus`,
  `BusName=com.contiautomotive.Multimedia.AudioManager`,
  `ExecStart=/usr/bin/AudioManager -c/usr/lib/libpluginController.so -r/usr/lib/audiomanager/routing -l/usr/lib/audiomanager/command`,
  user `audmgr`.

So "playback state via the real audio service with a null sink" = the stock
configuration plus a `Playback` D-Bus reply. **No audio mock is needed and none
should be written.** Whether `AudioManager` actually starts and routes in the
emulator is a separate runtime question (not observed in any media lane) and is
**not** required for the *rows* claim.

---

## 5. What the fixture must and must not do (summary card for the runtime lane)

### 5.1 Must

1. Build the device DB with `tools/media_cas_fixture.py build --device <id> --tracks N`
   (schema v1, `class 0x100`, both basic and `clean_*` views).
2. Stage it at `/var/lib/mms/<id>.db` **before** the app launch and log
   `NAC_MEDIA_CAS_FIXTURE_READY path=… rows=… sha256=…`.
3. Use the **same** `<id>` string as the `SDevice` first string, so the app's
   `uuid` and the file name agree. For the local store the special case is
   `jukebox`; the id the app actually passes is **inferred, not proven** —
   staging `jukebox.db` plus one `<SDevice-uuid>.db` in the same boot and
   keeping whichever the open marker names is the safe form.
4. Attach the app stream and use the **focus/activate** input channel for
   SOURCES, not raw `handleMouseEvent` (run1 proved raw mouse is consumed by
   `BaseScreen` and produces no redraw).
5. Differential row proof, no OCR: same screen with **3 rows** vs **7 rows**
   must differ in the list band, and both must differ from a pre-fixture empty
   capture of the same screen. Human review of the PNGs is still required
   before saying "rows render".

### 5.2 Must not

- Not seed PCL/RCT as a substitute for rows (it cannot produce them; §5.4).
- Not answer list members over D-Bus.
- Not interpose the row-returning `MMS_DB*` functions.
- Not write `/etc`, shipped QML/binaries, NAND/eMMC/SWL, or the firmware image.
- Not count "file exists" or "open_v2 CREATE made a 0-byte DB" as a row claim.

### 5.3 Fail-closed acceptance lines (all required for a rows claim)

```text
NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/<id>.db rows=<N> sha256=<pin>
NAC_MMS_MOCK_NAME_OWNED name=com.contiautomotive.Multimedia
NAC_MMS_MOCK_REPLY … member=ListDevices devices=1 sig=a(ssssiu)
NAC_TILE_APP_LAUNCH tile=media pid=… bin=/usr/bin/ovip/Media/MediaApp
NAC_CAS_SEED open_req=/var/lib/mms/<id>.db          ← the open actually happened
     (or NAC_STAT_SPY open path=/var/lib/mms/<id>.db rc=0)
<pixels> real MEDIA list frame with a row-band delta vs empty and vs N
```

Missing `open_req` ⇒ **no-claim**, whatever the DB contains. That is the rule
this package exists to make explicit.

### 5.4 PCL/RCT, for the record

`MediaPersistencyMain` ctor @ `libMediaAppLogic` `0x37cfc3e0` →
`pclInitLibrary("ovip-sys-media-app", 0)` @ `0x37cfc478`. Keys:
`ERG_OVIP_ENT_DEVS_IDS_MAPPING`, `ERG_OVIP_ENT_REMOTE_DEV_PLAYMODE_INFO`,
`ERG_OVIP_ENT_LOCAL_DEV_PLAYMODE_INFO`, `ERG_OVIP_ENT_USB_MAPPING`,
`ERG_OVIP_ENT_USB_SERIAL_NUM`, `ERG_OVIP_ENT_LAST_CONNECTED_DEVICES`,
`ERG_WAVE2_ENT_LAST_USB_SOURCE`. These affect last-source / play-mode resume
only. Seeding them can change which source is **auto-selected**, which is
interesting for the *trigger* question (§6) — but it is still not a track row.

---

## 6. The open discriminator (next observation, one gated run)

The static result (§3) says the open is not launched from anywhere in the
image. Two honest outcomes are possible, and the run must distinguish them:

**Observation O1 — does any CAS open happen at all, and from where?**

Stage fixture + provider as in §5, attach the `MMS_DB_open_database` observer
and the `open` stat spy, then:

1. record from launch (expect none — corroborates §3);
2. drive **SOURCES** through the focus/activate channel and record again;
3. if O2 shows a per-device select member, answer it and record again.

Accept line: `NAC_CAS_SEED open_req=/var/lib/mms/<id>.db`.

- **Line present** → the trigger is a real user-visible select; the fixture
  path is validated and the next step is the 3-vs-7 differential (§5.1-5).
- **Line absent after all three** → the in-process CAS read is **dead code in
  this image** for the local store. That is the finding, and it moves G5 to a
  different question: either the stock writer `mms` must index a staged jukebox
  tree (branch "a", `/media/datastore_rw/jukebox` + `mms.service` start), or the
  Media library is only ever populated for a source the emulator does not
  present. **Do not add a row interposer to "make rows appear"** — that would be
  a fake render under G8/D8.

**Observation O2 — does the app send a device-select member we never saw?**
Run1's D-Bus trace shows only `ListDevices` (28×). The next run must capture
**all** members on `com.contiautomotive.Multimedia.*` and on
`com.contiautomotive.Multimedia.AudioManager`, because a select that goes to
the audio manager rather than the MMS manager would explain the missing trigger.
The `NAC_MMS_MOCK_UNHANDLED` stream already records what the mock was asked and
not taught; it must be read as a call inventory, not as an error list.

**Timebox:** ~90 min per unknown per the RE policy. §3 is answered; O1/O2 need
a runtime slot that this offline package does not have.

---

## 7. Reproduce every pin (read-only)

```sh
R=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root

shasum -a 256 \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  $R/usr/lib/libcas-mms.so $R/usr/lib/libcas-mms-plugin.so \
  $R/usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0 \
  $R/usr/bin/ovip/Media/MediaApp $R/usr/bin/mms $R/usr/bin/AudioManager $R/etc/mms.conf

# §2 corrected vtable tail (slots are R_ARM_RELATIVE; in-place addend = absolute target)
python3 tools/armdis.py \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  0x37c32094 0x37c32100            # closeDb  (vt+0x100)
python3 tools/armdis.py \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  0x37c315ac 0x37c31600            # setCleanMetadata (vt+0x104)
python3 tools/armdis.py \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  0x37c31784 0x37c318a8            # openDbAllowed sets *(u8)(this+0x24) (vt+0x10c)

# §3 the negative: no caller of openDb anywhere
python3 tools/find_plt_callers.py \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  '_ZN13CasController16MMSCasController6openDbERK7QString'      # 0 call sites
python3 tools/armdis.py \
  $R/usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0 0x37d3dd38 0x37d3dde0
#   -> ldr r3,[r12,#0x100] (closeDb) and [r12,#0x104] (setCleanMetadata)

# §4.2 the open itself: %s/%s.db, 3 retries, no gate
python3 tools/armdis.py \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  0x37c32c4c 0x37c32e90
strings -a -t x $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  | grep -E 'mms_rw_dir|%s/%s\.db'

# §4.3 playback shape and state codes
objdump -T $R/usr/lib/libcas-mms.so | grep MMS_PRINT_playback_state
objdump -d --start-address=0x37ac4444 --stop-address=0x37ac4470 $R/usr/lib/libcas-mms.so

# §4.5 null audio is stock
grep -nE 'module-null-sink|set-default-sink' $R/etc/pulse/default.pa
grep -E 'audio_dev_type|mms_rw_dir|jukebox_path' $R/etc/mms.conf
```

---

## 8. Observation vs inference vs no-claim

**Observations (static, these SHAs, evidenced above):**

- `MMSCasController` vtable tail: `vt+0x100 closeDb`, `vt+0x104 setCleanMetadata`,
  `vt+0x108 initializeVariant`, `vt+0x10c openDbAllowed` (§2).
- `openDb` builds `%s/%s.db` from `mms_rw_dir`, calls `MMS_DB_open_database` in a
  3-retry loop, with no precondition (§2).
- No caller of `openDb`/`initialize` in `libAfw…so`; no virtual call to slots
  0x100–0x10c in it (§3, scans 1–3).
- App `initializeVariantCas`/`openDbAllowed` hit slots 0x100/0x104 and have no
  `BL` caller and no vtable-slot caller (§3, scans 4–5).
- Clean-metadata is a process-global `.bss` flag, not a DB property (§4.2).
- `/etc/pulse/default.pa` already sets a null sink; `mms.conf` uses pulse (§4.5).
- `AudioManager` is `com.contiautomotive.Multimedia.AudioManager` (§4.5).

**Inferences (not proof):**

- The device id the app passes to `openDb` for the local store is `jukebox`
  (special case proven; the value passed is not).
- The open is intended to follow a source selection driven by a state machine.
- `mms.service` is not running in the HMI lane (config says so; verify `pidof mms`).

**No-claim / open:**

1. **The open trigger** (§6) — the whole reason this contract exists.
2. Whether the shipped `AudioManager` starts and routes in the emulator.
3. The exact `SDevice` string field semantics beyond string-1 = id.
4. PCL record payload layouts (needed only for auto-resume; not for rows).

---

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
