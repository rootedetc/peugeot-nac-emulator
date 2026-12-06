# Media CAS in-process seed — exact `MMS_DB_*` surface and a data-only seeding design (2026-12-06)

**Lane:** W40 `zeron/orch-re-media-seed` · **worktree** `orch-re-media-seed`
· **scope:** offline static RE only, no QEMU, no runtime claim.
**Honesty:** `vehicle_tested=false`, `installable=false`.
**Extends:** `notes/re/media-data-path-2026-12-04.md` (lane `zeron/orch-media-path`)
— that note proved the CAS boundary; this note pins the **complete call surface**
the app imports, the **DB location/owner**, and a concrete **in-process seeding
mechanism** (fixture writer + `MMS_DB_open_database` interposer).

Firmware root for every pin (read-only):
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`.

REA native disassembler providers are unavailable on this macOS host
(Ghidra `unsupported_version`, Hopper `executable_missing`, IDA/Kuna
`not_configured`), so function bodies were read with `/usr/bin/objdump`
(ARM ELF32 works); the export/import tables and `DT_NEEDED` came from REA's
portable readers (evidence ids below).

---

## 0. Verdict (one paragraph)

The Media tile's **library/track rows are read in-process**, not over D-Bus.
`MediaApp` loads the QSF plugin `libAfwMediaAppFrameworkService.so` in-process;
that plugin has `DT_NEEDED libcas-mms.so` **first** and imports **26 `MMS_DB*`
functions** from it. The reader opens a **SQLite CAS database at
`/var/lib/mms/<device>.db`** (`mms_rw_dir=/var/lib/mms` in `/etc/mms.conf`),
with **schema version 1** (2 is the settings DB) and audio rows carrying
**`class = 0x100`**. The directory is created at boot by
`/etc/tmpfiles.d/mms.conf`, and in the stock lane the rootfs is attached
`format=raw,snapshot=on`, so a runtime file there is ephemeral and the base
image is never written.
**Seed mechanism:** write a version-1 SQLite fixture in the recovered schema to
that exact path (real format, real reader), and optionally preload an interposer
for `MMS_DB_open_database(path, &db)` that **logs the app's requested device
path** and can **redirect** it to the fixture. Both use only shipped code; no
D-Bus member carries rows, no QML/binary bytes change, and the pixels remain the
shipped `MediaApp`. **No-claim:** whether/when `MMSCasController::openDb` is
called (launch vs after SOURCES selection) is not statically pinned; the
interposer/stat-spy open line is the discriminator.

---

## 1. Pinned artifacts

| role | path in rootfs | SHA-256 |
|---|---|---|
| CAS reader library (defines `MMS_DB*`) | `usr/lib/libcas-mms.so` | `4eddc071cf16a874cfe40268dd1cec00a42feddb6197e6299fb3697e21c19582` |
| in-process AppFwk plugin (imports `MMS_DB*`) | `usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so` | `8407816c2be8c67a25e6accee93bf69c8025aa6617e66c11272c5e45e1614c98` |
| CAS schema/writer plugin | `usr/lib/libcas-mms-plugin.so` | `93900ddf93a3cb674ac02f23fd2e44882c99dc4aa7945bb6b0d89555f0492f76` |
| MMS service / normal DB writer | `usr/bin/mms` | `6fc6c39f1369058c36814db4620cd31bc3bbc490ad2610de0ce407e953f54a76` |
| Media app shell | `usr/bin/ovip/Media/MediaApp` | `3d08586365342a369bf098aaaa15ad74374bae77e43280906c539accb70e98a5` |
| app logic layer | `usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0` | `6a6a19095602a1960e8f9acdda37f3da408d01acd531e0a87a879a40483019d2` |
| MMS config | `etc/mms.conf` | `45de17faa7b9064dfec6e5b2900b0d586bb3683171a096532998f52026d718dc` |

`libcas-mms.so` is `elf32-littlearm`, PT_LOAD base **0x37ac0000**, so
**file offset = vaddr − 0x37ac0000**. `libAfw…so` base is 0x37c10000
(`file offset = vaddr − 0x37c10000`). `libcas-mms-plugin.so` base 0x37b10000.

REA evidence ids: exports of `libcas-mms.so`
`ev_ee37913e141ceccacf601bb1ed6c3e39724c5caffa8d2dd91a82b347eb4ba565`;
`DT_NEEDED` of `libAfw…so`
`ev_a9e286f647fa9b04affa8cea6d2d221920c04ffcaa5df7e892f3cb1c60efaf8b`;
`DT_NEEDED` of `MediaApp`
`ev_c9f61de7e041d7c7ddbca4736154327627fd5f80f6143eddfd929d26cac17975`;
exports of `libAfw…so`
`ev_348c459a2ef64801f9a0babdc1d5514a04f9baaec6534284946f030da6371d4d`;
`DT_NEEDED` of `libcas-mms-plugin.so`
`ev_4fb1ac93360d6d47e946b6cba3f9ac9473e14f2357e4fb9afc205a844a7a8a4b`.

---

## 2. The exact in-process surface

### 2.1 Why the read is in-process

`libAfwMediaAppFrameworkService.so` `DT_NEEDED` order starts:

```
index 0  libcas-mms.so
index 1  libcas-mms-plugin.so
index 2  libdlt.so.2
...
index 6  libsqlite3.so.0
```

(REA `inspect_elf_dependencies`, evidence
`ev_a9e286f647fa9b04affa8cea6d2d221920c04ffcaa5df7e892f3cb1c60efaf8b`.)

`MediaApp` itself does **not** list `libcas-mms.so`; it loads
`libAfw…so` as a QSF plugin, and the plugin's `MMS_DB*` references resolve to
`libcas-mms.so` in the **same address space**. There is no separate
media-library service for rows. (This matches the prior note's `QServiceManager::
loadInterface` finding; the D-Bus members only cover device/source and playback.)

### 2.2 The 26 `MMS_DB*` imports and their definitions

`objdump -T` on `libAfw…so` shows these **undefined** dynamic symbols; each is
defined in `libcas-mms.so` at the address below (REA export evidence
`ev_ee37913e141ceccacf601bb1ed6c3e39724c5caffa8d2dd91a82b347eb4ba565`).

| `libAfw…so` import | `libcas-mms.so` vaddr | file off | size |
|---|---|---|---|
| `MMS_DB_attach_database` | `0x37ac71dc` | `0x71dc` | `0x10c` |
| `MMS_DB_close_database` | `0x37ac6b60` | `0x6b60` | `0xb0` |
| `MMS_DB_create_unicode_collation` | `0x37ac6e48` | `0x6e48` | `0x1d0` |
| `MMS_DB_enable_empty_end_sorted` | `0x37ad02a4` | `0x102a4` | `0xa0` |
| `MMS_DB_get_num_tracks` | `0x37acb054` | `0xb054` | `0x198` |
| `MMS_DB_is_using_clean_metadata` | `0x37ac5940` | `0x5940` | `0x50` |
| `MMS_DB_is_using_clean_metadata_ex` | `0x37ac6a20` | `0x6a20` | `0x140` |
| **`MMS_DB_open_database`** | **`0x37ac7018`** | **`0x7018`** | **`0x1c4`** |
| **`MMS_DB_query`** | **`0x37ac6c10`** | **`0x6c10`** | **`0x238`** |
| `MMS_DB_use_clean_metadata_ex` | `0x37ac67fc` | `0x67fc` | `0x224` |
| `MMS_DBs_browse_category_count` | `0x37acde8c` | `0xde8c` | `0xa8` |
| `MMS_DBs_browse_category_image_ids` | `0x37acedb4` | `0xedb4` | `0x4dc` |
| `MMS_DBs_browse_category_strings` | `0x37ace67c` | `0xe67c` | `0xd0` |
| `MMS_DBs_browse_category_track_ids` | `0x37ace87c` | `0xe87c` | `0x538` |
| `MMS_DBs_browse_file_count` | `0x37acc67c` | `0xc67c` | `0x434` |
| `MMS_DBs_browse_file_entries_ex` | `0x37acd18c` | `0xd18c` | `0xa0` |
| `MMS_DBs_get_image_info` | `0x37ac8b48` | `0x8b48` | `0x2bc` |
| `MMS_DBs_get_multiple_track_info` | `0x37acf290` | `0xf290` | `0x6d0` |
| `MMS_DBs_get_num_tracklists` | `0x37acb94c` | `0xb94c` | `0x2d4` |
| `MMS_DBs_get_total_basic_track_count` | `0x37acb1ec` | `0xb1ec` | `0x254` |
| `MMS_DBs_get_track_info` | `0x37ac9254` | `0x9254` | `0x2d0` |
| `MMS_DBs_get_track_path_from_id` | `0x37ac8204` | `0x8204` | `0x260` |
| `MMS_DBs_get_tracklist_ids` | `0x37acc5a4` | `0xc5a4` | `0x6c` |
| `MMS_DBs_get_tracklist_info` | `0x37acaaf0` | `0xaaf0` | `0x234` |
| `MMS_DBs_get_tracklist_track_ids` | `0x37aca808` | `0xa808` | `0x2e8` |
| `MMS_DBs_rename_tracklist` | `0x37acae58` | `0xae58` | `0x1fc` |

`MMS_DB_check_database_version` is **not** imported by `libAfw…so` (verified:
`objdump -T` finds no such UND); it is imported by `libcas-mms-plugin.so`
(`objdump -T`, UND) and defined in `libcas-mms.so` at **0x37ac7540** (file
`0x7540`, size `0x47c`). So the reader's own object does not run the version
gate; the gate belongs to the init/writer path. A fixture should still carry
`db_scheme_version = 1`, because an init/writer path or a later browse can run
the check and a wrong/absent row is rejected before rows are served.

### 2.3 Function-level signatures (from the disassembly)

All are ARM AAPCS (`r0..r3`), ARM32.

* **`MMS_DB_open_database(const char *path, sqlite3 **ppDb)` @ 0x37ac7018**
  (`0x37ac7018`–`0x37ac71dc`): `r0 = path`, `r1 = &db`. Null path → return
  **200**; calls `sqlite3_open_v2(path, ppDb, 6, NULL)` (`6 = READWRITE|CREATE`);
  null handle → return **7**; `sqlite3_busy_timeout(db, 3000)`; then **tail-calls**
  `MMS_DB_query(db, "PRAGMA foreign_keys = on", NULL, NULL)` and returns its
  result. (`PRAGMA foreign_keys = on` string @ vaddr `0x37ad2e35`; `%s/%s.db`
  is elsewhere — see §3.)
* **`MMS_DB_query(sqlite3 *db, const char *sql, callback, void *userdata)` @
  0x37ac6c10** (`0x37ac6c10`–`0x37ac6e48`): null `sql` → **200**, null `db` →
  **201**; `sqlite3_exec` with a busy retry loop.
* **`MMS_DB_check_database_version(const char *path, sqlite3 **ppDb)` @
  0x37ac7540** (`0x37ac7540`–`0x37ac79bc`): takes the basename via `strrchr(path,
  '/')`; if basename is **`mms_settings.db`** (string @ vaddr `0x37ad306e`) the
  expected version is **2**, otherwise **1** (`mov r9,#2` @ 0x37ac7608,
  `mov r9,#1` @ 0x37ac7644); prepares `SELECT version FROM db_scheme_version`
  (string @ vaddr `0x37ad2f0c` / file `0x130cc`). Prepare failure → **202**.

Observation (disassembly): `MMS_DB_open_database` does **not** itself run the
version check; it opens and applies the foreign-key pragma. The version check is
a separate entry point used by the init/writer path. To be safe and honest, the
fixture includes a valid `db_scheme_version = 1` row; a reader-only fixture that
omits it would risk a later `202` if any loaded path runs the check.

---

## 3. Where the DB lives, and what opens it

### 3.1 Path

`libAfw…so` `MMSCasController::openDb(const QString&)` @ **0x37c32b48**
(file `0x22b48`):

1. `MMS_CONF_get_param("mms_rw_dir")` @ 0x37c32c60 — the pc-relative string at
   0x37c32c64 resolves to **`mms_rw_dir`** (vaddr 0x37c973c4).
2. `sqlite3_mprintf("%s/%s.db", mms_rw_dir, device)` — format string
   **`%s/%s.db`** @ vaddr **0x37c97440** (file `0x87440`).
3. `MMS_DB_open_database@plt` call @ **0x37c32e58** (file `0x22e58`).
4. `MMS_DB_attach_database@plt` @ 0x37c32e84, `MMS_DB_create_unicode_collation@plt`
   @ 0x37c32fe0.
5. `SELECT directory FROM directorys LIMIT 1 OFFSET 0` (string @ file `0x8751c`)
   → device root; the literal **`jukebox`** (file `0x875a4`) and regex
   **`^(/media/[^/]+).*$`** (file `0x875ac`) select the `/media/…` root for the
   local store.

### 3.2 Config

`/etc/mms.conf` (`[MMS]`):

```
mms_rw_dir=/var/lib/mms
jukebox_path=/media/datastore_rw/jukebox
media_engine=cinemo
audio_dev_type=pulse
```

So the normal device DB path is **`/var/lib/mms/<device>.db`**; the local-store
device id is `jukebox` (special-cased in `openDb`). For a USB-shaped source the
id is whatever the app passes.

### 3.3 Directory exists at runtime

`/etc/tmpfiles.d/mms.conf`:

```
d /var/lib/mms 0770 media media -
d /var/lib/jukebox 0770 media media -
d /tmp/oip-media 0770 media media -
```

`/var/lib/mms` is **absent from the image** but created by systemd-tmpfiles at
boot. In the stock lane the rootfs is attached `format=raw,snapshot=on`
(`tools/qemu_rt3.py`), so
anything written there is ephemeral; the base `rootfs-sd.img` is never written.

### 3.4 Which process opens it

| role | process | evidence |
|---|---|---|
| **reader** (rows for the list) **when the open happens** | `MediaApp` (`/usr/bin/ovip/Media/MediaApp`) + in-process `libAfw…so` + `libcas-mms.so` | `DT_NEEDED`, QSF plugin load, `openDb` above |
| **normal writer** | `/usr/bin/mms` (`mms.service` `ExecStart=/usr/bin/mms`), via `libcas-mms-plugin.so` | service file + plugin `DT_NEEDED`/UND |

In the HMI lane `mms.service` is `WantedBy=unfocussed.target` (not
`multi-user.target`) and `mms-device-monitor.service` is masked in
`emulator-rt/guest/stock-overlay/mask.list`; so the writer is normally **not**
running and a fixture at `/var/lib/mms/<device>.db` is not clobbered. This is a
measured config fact plus an inference about the lane; re-check `pidof mms`
before seeding.

**No-claim (open trigger):** the prior note found no direct in-image caller of
`MMSCasController::openDb`/`initialize` (only PLT/GOT), so *when* the reader
opens the DB is not statically pinned. The interposer/stat-spy log decides it;
do not claim rows from "file exists" alone.

---

## 4. Schema the fixture must speak (version 1, class 0x100)

The DDL lives in `libcas-mms-plugin.so` (sha256
`93900ddf93a3cb674ac02f23fd2e44882c99dc4aa7945bb6b0d89555f0492f76`); offsets
are file offsets into that `.so`:

```
0x10c2c  CREATE TABLE IF NOT EXISTS basic_track_data (
             track_id INTEGER PRIMARY KEY, filename TEXT, directory_id INTEGER,
             class INTEGER, flags INTEGER)
0x12c1a  CREATE TABLE IF NOT EXISTS %ss (%s_id INTEGER PRIMARY KEY, %s TEXT)
0x12cfa  CREATE TABLE IF NOT EXISTS %s_data (
             track_id INTEGER PRIMARY KEY, title TEXT, artist_id INTEGER,
             album_id INTEGER, genre_id INTEGER, composer_id INTEGER,
             year TEXT, album_art_id INTEGER, track_number INTEGER,
             disc_number INTEGER, track_duration INTEGER, size INTEGER,
             subtype INTEGER, resolution_width INTEGER,
             resolution_height INTERGER, aspect_x INTERGER, aspect_y INTERGER,
             FOREIGN KEY(track_id) REFERENCES basic_track_data(track_id)
             ON DELETE CASCADE)
0x12efc  CREATE VIEW IF NOT EXISTS %s_combine_view AS SELECT
             basic_track_data.track_id AS track_id, filename,
             basic_track_data.directory_id AS directory_id, class, flags,
             directory, title, ..._data.artist_id AS artist_id, artist, ...
             FROM basic_track_data NATURAL JOIN %s_data
             NATURAL JOIN directorys NATURAL JOIN artists
             NATURAL JOIN albums NATURAL JOIN genres NATURAL JOIN composers
0x131a7  clean_%s_data variant (…) with match_level, provider_track_id
0x1337a  clean combine view joins clean_artists/… instead of artists/…
0x136f0  CREATE TABLE IF NOT EXISTS tracklist_listing (
             id INTEGER PRIMARY KEY, table_name TEXT, tracklist_label TEXT,
             tracklist_id INTEGER, class INTEGER, …)
0x13991  CREATE TABLE IF NOT EXISTS image_data (…)
0x13da2  CREATE TABLE IF NOT EXISTS device_settings (key TEXT PRIMARY KEY, value BLOB)
```

Class mask is pinned in `libcas-mms-plugin.so`:
`MMS_DB_mm_player_init` does `mov r1,#256` @ **0x37b1bfe0** (file `0xbfe0`)
before `MMS_DB_create_tracklist_view("all_audio_tracklist")`, and `mov r1,#512`
@ **0x37b1c0c0** (file `0xc0c0`) for `all_video_tracklist`. Therefore
**audio rows are `class = 0x100`**, video `0x200`.

Minimal *device* DB (a correct, self-contained seed):

```sql
CREATE TABLE db_scheme_version (
  version INTEGER, created_date DATE default CURRENT_TIMESTAMP);
INSERT INTO db_scheme_version(version) VALUES (1);

CREATE TABLE directorys (directory_id INTEGER PRIMARY KEY, directory TEXT);
CREATE TABLE artists    (artist_id  INTEGER PRIMARY KEY, artist  TEXT);
CREATE TABLE albums     (album_id   INTEGER PRIMARY KEY, album   TEXT);
CREATE TABLE genres     (genre_id   INTEGER PRIMARY KEY, genre   TEXT);
CREATE TABLE composers  (composer_id INTEGER PRIMARY KEY, composer TEXT);
INSERT INTO directorys VALUES (1, '/media/datastore_rw/jukebox');
INSERT INTO artists VALUES (1,'Fixture Artist');
INSERT INTO albums  VALUES (1,'Fixture Album');
INSERT INTO genres  VALUES (1,'Fixture Genre');
INSERT INTO composers VALUES (1,'Fixture Composer');

CREATE TABLE basic_track_data (track_id INTEGER PRIMARY KEY, filename TEXT,
  directory_id INTEGER, class INTEGER, flags INTEGER);
CREATE TABLE audio_data (track_id INTEGER PRIMARY KEY, title TEXT,
  artist_id INTEGER, album_id INTEGER, genre_id INTEGER, composer_id INTEGER,
  year TEXT, album_art_id INTEGER, track_number INTEGER, disc_number INTEGER,
  track_duration INTEGER, size INTEGER, subtype INTEGER,
  resolution_width INTEGER, resolution_height INTEGER, aspect_x INTEGER,
  aspect_y INTEGER,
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
  FROM basic_track_data
  NATURAL JOIN audio_data NATURAL JOIN directorys
  NATURAL JOIN artists NATURAL JOIN albums NATURAL JOIN genres
  NATURAL JOIN composers;

INSERT INTO basic_track_data VALUES (1,'01-fixture-track.mp3',1,256,0);
INSERT INTO audio_data VALUES
  (1,'Fixture Track One',1,1,1,1,'2026',0,1,1,215,0,0,0,0,0,0);

CREATE TABLE tracklist_listing (id INTEGER PRIMARY KEY, table_name TEXT,
  tracklist_label TEXT, tracklist_id INTEGER, class INTEGER);
CREATE VIEW all_audio_tracklist AS
  SELECT 1 AS idx, track_id FROM basic_track_data
  WHERE class & 256 ORDER BY LOWER(filename);
```

A tested builder/checker already exists on the `zeron/orch-media-path` lane:
`tools/media_cas_fixture.py` (`build` / `check`, emits
`NAC_MEDIA_CAS_FIXTURE_BUILT … sha256=…`). Use it rather than hand-writing SQL.
**Unknown (no-claim):** which metadata mode the shipped config uses
(`MMS_DB_is_using_clean_metadata`); if the first run reports clean metadata,
add the `clean_*` tables/views (`0x131a7`/`0x1337a`) and retry.

---

## 5. Concrete in-process seeding mechanisms

### 5.1 Mechanism A (recommended): fixture writer at the real path

The shipped reader opens the file itself; writing a real-format SQLite DB is the
most honest "seed" because every row still comes from the shipped CAS code.

1. Build the fixture **offline** with `media_cas_fixture.py` (3 and 7 rows, same
   device id, schema version 1, class 0x100).
2. Pack it under `/tmp/nac/assets/media-cas/<device>.db`.
3. A guest hook (opt-in, e.g. `50-media-cas-fixture.sh`) copies it to
   **`/var/lib/mms/<device>.db`** *before* `MediaApp` launches, and logs
   `NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/<device>.db rows=N sha256=…`.
4. Keep the fixture file readable by the app's user (`media`, mode 0644/0660).
5. Launch the media tile with the existing stat spy
   (`NAC_RT_STAT_SPY=1`; the tile launcher reads that name) and require a real open:
   `NAC_STAT_SPY open path=/var/lib/mms/<device>.db rc=0`.

Constraints: the device id must be the one the app actually requests
(`jukebox` is the local-store special case, but this is inferred); if it asks
for a UUID, either stage `<uuid>.db` too or use Mechanism B to redirect. The
version row must be 1; audio rows must be class 0x100. This writes only into the
snapshot overlay (`snapshot=on`), never the base image.

### 5.2 Mechanism B (in-process interposer): `LD_PRELOAD` on `MMS_DB_open_database`

This is the direct "seed via `MMS_DB_*`, not D-Bus" instrument. It is also the
**discriminator** for the open-trigger no-claim: it logs the exact path the app
asks for and can make the fixture independent of the device id.

Why it works: `libAfw…so`'s reference to `MMS_DB_open_database` is an
**undefined dynamic symbol resolved through the global scope** (a PLT call). A
preloaded object that exports the same name is searched first, so it preempts
`libcas-mms.so`. `libcas-mms.so` exports it default-visibility, so no special
flag is needed beyond being earlier in `LD_PRELOAD`.

Signature (ARM32, from §2.3): `int MMS_DB_open_database(const char *path,
sqlite3 **ppDb)`. Design sketch (not built in this offline lane):

```c
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef int (*cas_open_fn)(const char *, void **);

int MMS_DB_open_database(const char *path, void **ppDb) {
    static cas_open_fn real_open;
    if (!real_open)
        real_open = (cas_open_fn)dlsym(RTLD_NEXT, "MMS_DB_open_database");

    const char *base = strrchr(path, '/');
    base = base ? base + 1 : path;

    const char *seed = getenv("NAC_RT_CAS_SEED_DB");
    /* never redirect the settings DB: basename selects expected version 2 */
    if (seed && strcmp(base, "mms_settings.db") != 0) {
        fprintf(stderr, "NAC_CAS_SEED open_req=%s redirect=%s\n", path, seed);
        return real_open(seed, ppDb);
    }
    fprintf(stderr, "NAC_CAS_SEED open_req=%s redirect=none\n", path);
    return real_open(path, ppDb);
}
```

Wiring: the media tile's `LD_PRELOAD` is assembled in
`emulator-rt/guest/nac-tile-apps.sh` (`preload=$NAC_DIR/libNacStreamBridge.so`,
then optional `libNacStrlenGuard.so`/`libNacCrash.so`). Add an opt-in
`NAC_TILE_CAS_SEED=1` that prepends `libNacCasSeed.so`; set
`NAC_RT_CAS_SEED_DB=/var/lib/mms/jukebox.db` (or the fixture path). This changes
**no shipped bytes** and draws nothing.

What the markers decide:

* `NAC_CAS_SEED open_req=/var/lib/mms/<id>.db` → the CAS open **does** happen
  in-process; `<id>` is the real device id; the fixture can be named to match or
  redirected.
* no line at all → `openDb` is not reached at launch; the next discriminator is
  to click **SOURCES** (and the advertised device row) and re-check. A missing
  open is a no-claim, not a pass.

### 5.3 What not to do

* Do **not** interpose the row functions (`MMS_DBs_get_track_info`,
  `MMS_DBs_browse_category_track_ids`, `MMS_DB_get_num_tracks`, …) to fabricate
  rows. That fakes the interface the shipped app already implements; the fixture
  DB read by the real CAS code is the honest mechanism. The interposer's job is
  **log/redirect the open**, not replace the reader.
* Do **not** answer `ListTrackLists`/`GetTrackList` over D-Bus as if rows came
  from there — the shipped app does not use those for the local library, so that
  would prove nothing about the CAS path.
* No QML edits, no host-drawn rows, no pre-rendered frames, no writes to
  `/etc`, shipped binaries, NAND/eMMC/SWL.

### 5.4 Relationship to the D-Bus half (so the two claims stay separate)

`ListDevices` (`com.contiautomotive.Multimedia.Manager`) supplies the **source/
device row** and may be the trigger that makes the app select/open the CAS DB.
It **cannot** supply track rows. Keep the mock for the source row; use the
fixture DB for rows. A pass sentence must name both facts it actually observed.

### 5.5 Not the library: PCL/RCT remembers state only

`libMediaAppLogic.so` calls `pclInitLibrary("ovip-sys-media-app", 0)` and only
reads/writes remembered-state keys (pinned in the prior note §2.5, not
re-derived here):

```
ERG_OVIP_ENT_DEVS_IDS_MAPPING
ERG_OVIP_ENT_REMOTE_DEV_PLAYMODE_INFO
ERG_OVIP_ENT_LOCAL_DEV_PLAYMODE_INFO
ERG_OVIP_ENT_USB_MAPPING
ERG_OVIP_ENT_USB_SERIAL_NUM
ERG_OVIP_ENT_LAST_CONNECTED_DEVICES
ERG_WAVE2_ENT_LAST_USB_SOURCE
```

These affect last-source/play-mode resume, **not** the track rows; do not seed
them as a substitute for the CAS DB. The payload layouts were not recovered and
are not needed for this task.

---

## 6. Observations vs inferences, and no-claim items

**Observations (static, evidenced):**

* `libAfw…so` NEEDED `libcas-mms.so` first; 26 `MMS_DB*` UND symbols (§2.2).
* Exact definition addresses/sizes in `libcas-mms.so` (§2.2).
* `MMS_DB_open_database` = `(path, &db)`, `sqlite3_open_v2(…,6,…)`, busy 3000,
  then `PRAGMA foreign_keys = on` (§2.3).
* `MMS_DB_check_database_version` expects 1, or 2 for `mms_settings.db` (§2.3).
* `openDb` reads `mms_rw_dir`, formats `%s/%s.db`, calls
  `MMS_DB_open_database`/`attach`/`create_unicode_collation` (§3.1).
* `/etc/mms.conf` says `/var/lib/mms`; `/etc/tmpfiles.d/mms.conf` creates it.
* stock-lane rootfs is `format=raw,snapshot=on`; base never written.
* audio class 0x100 at plugin 0x37b1bfe0/0x37b1c0c0.

**Inferences (not proven):**

* The app passes `jukebox` for the local store (special-case is proven; the
  value it passes is inferred).
* The writer `mms` is not running in the HMI lane (config suggests it; verify
  `pidof mms`).
* Whether the fixture's `audio_combine_view` shape is enough without `clean_*`
  depends on the metadata mode.

**No-claim / open:**

1. **CAS open trigger** (highest): launch vs SOURCES selection; no in-image
   caller of `openDb`. Discriminator = `NAC_CAS_SEED open_req=…`.
2. **Device id** the app requests (jukebox vs SDevice uuid).
3. **Clean vs basic metadata** in the shipped config.
4. **PCL/RCT payloads** for remembered device/last source — not needed for rows
   (prior note §2.5), out of scope here.

---

## 7. Single next observation that moves B9

One gated media-tile run with the fixture staged at the real path **and** the
`MMS_DB_open_database` interposer logging:

```
fixture:      /var/lib/mms/jukebox.db   (schema version 1, class 0x100)
preload:      libNacCasSeed.so  (NAC_RT_CAS_SEED_DB=/var/lib/mms/jukebox.db)
observers:    NAC_RT_STAT_SPY=1
accept line:  NAC_CAS_SEED open_req=/var/lib/mms/<id>.db   (CAS open, in-process)
or            NAC_STAT_SPY open path=/var/lib/mms/<id>.db rc=0
```

* Line present → the in-process CAS open is proven, the real device id is known,
  and (with the fixture) the rows are data-driven by the shipped reader.
* Line absent → `openDb` is not reached at launch; next discriminator is the
  SOURCES click. Do not claim rows from file existence.

---

## 8. Reproduce the pins (all read-only)

```sh
R=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
shasum -a 256 $R/usr/lib/libcas-mms.so \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so \
  $R/usr/lib/libcas-mms-plugin.so $R/usr/bin/mms $R/etc/mms.conf

objdump -T $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so | grep MMS_DB
objdump -T $R/usr/lib/libcas-mms.so | grep 'MMS_DB_open_database\|MMS_DB_query'
objdump -d --start-address=0x37ac7018 --stop-address=0x37ac71dc $R/usr/lib/libcas-mms.so
objdump -d --start-address=0x37ac7540 --stop-address=0x37ac79bc $R/usr/lib/libcas-mms.so
objdump -d --start-address=0x37c32b48 --stop-address=0x37c33700 \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so | grep -A2 MMS_DB_open_database
strings -a -t x $R/usr/lib/libcas-mms-plugin.so | grep -E 'CREATE (TABLE|VIEW)|basic_track_data'
cat $R/etc/mms.conf | grep -E 'mms_rw_dir|jukebox_path'
cat $R/etc/tmpfiles.d/mms.conf
```

`vehicle_tested=false`, `installable=false`.
