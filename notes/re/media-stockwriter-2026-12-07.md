# Stock writer branch — how track rows reach the Media app (2026-12-07)

**Lane:** G5/D5 media · worktree `fleet-media-stockwriter` · branch
`zeron/fleet-media-stockwriter` · **scope: offline static RE + fixture/harness
prep. No QEMU was run, no firmware was built, no runtime claim is made here.**
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

**Why this note exists.** The media open-trigger run3 returned verdict
`never`: all three moments sampled, zero `NAC_CAS_SEED open_req`, so the
in-process `MMSCasController::openDb` (0x37c32b48) is dead code in this image
(`notes/media-open-trigger-run-2026-12-07.md` §5, §6 fallback). The fallback is
the **stock writer branch**: let the shipped indexing component populate
`/var/lib/mms/<device>.db` from `/media/datastore_rw/jukebox`, then let the
shipped reader serve those rows.

This note answers four questions the run needs before it can be launched:

1. **which shipped component indexes** the jukebox tree (§1–§2),
2. **what starts it** and what that means for the emulator (§3),
3. **what file formats / metadata** it reads (§4),
4. **what the minimal fixture is** and how it reaches rows (§5).

---

## 0. Verdict in one page

| question | answer | where |
|---|---|---|
| Who indexes `/media/datastore_rw/jukebox`? | **`/usr/bin/media-player`**, run under the argv[0] alias `jukebox-player`, in the `Jukebox Player` mode. It is the only binary in the image that reads `jukebox_path` **and** has a directory walker (`list_dir` + `opendir`/`readdir_r`) writing `basic_track_data`. | §1 |
| Does `/usr/bin/mms` index? | **No.** `mms` never names `jukebox_path`, never walks a directory (`opendir`/`readdir` not imported), and has no `jukebox-player` literal. Its DB code is the *server* side: it creates/opens `<mms_rw_dir>/<device>.db` for device settings, tracklists and the Plugin.* D-Bus surface. | §1.2 |
| Does the jukebox get a child process from `mms`? | **Yes, but not the indexer.** `mms`'s spawn dispatcher branches on `class & 0xf10` (`0x14e50`): `0x10` → `%s -p %s -u %s %s` (`0x858bd`) around `ipod-player`/`avutility-player`/`AvVoiceRecorder`; class `0x800` + device type `0x802` → the **resident** path, which still forks (`0x15104`) and execs `ipod-player` with `%s %s` (`0x858c9`) — i.e. **the iPod plugin, never a jukebox player**. | §2.3 |
| What starts `jukebox-player` then? | **Nothing in this image does.** `/usr/bin/jukebox-player` **does not exist** (only `msc-player → media-player`); no systemd unit, udev rule, D-Bus activation or `mms-device-monitor` path references it. `mms-device-monitor` launches only `msc-/mmc-/cd-/dvd-/ipod-player`. | §3 |
| What formats does it index? | Extensions from `/etc/mms.conf` `product_audio_filetypes=mp3\|mp2\|ogg\|wav\|wma\|aac\|m4a\|m4b`, `product_img_filetypes`, playlists; per-file metadata via `get_metadata_from_file`/`get_extended_metadata`. **Not** a separate MMS metadata file — the audio files themselves are the metadata source. | §4 |
| Minimal fixture | a tiny directory tree with real, decodable audio files whose extension is in `product_audio_filetypes` — the indexer inserts one `basic_track_data` row per file and enriches it into `audio_data`. | §5 |
| Accept | the app reads rows: **`Manager.ListDevices` reports the jukebox device AND the app's card/source screen shows a row band that differs from the empty capture**, with `mms`/`jukebox-player` markers proving who wrote the DB. | §7 |

**The single most important static result:** the indexer exists and is real,
but **no shipped mechanism starts it in this image**. So the run's first
discriminator is not "do rows appear" — it is **"can the shipped indexer run at
all under the emulator, and does it write the schema-v1 DB the reader expects"**.
§3 lists the three honest ways to start it, in order of fidelity.

---

## 1. The indexer binary

### 1.1 Pinned artifacts

Firmware root (read-only, never written):
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`.

| role | path in rootfs | SHA-256 |
|---|---|---|
| **local/jukebox indexer** (`Jukebox Player` mode) | `usr/bin/media-player` | `ef4780ed634e92e7f82d0656a9e0d89b4e0c997ec4d274ec141a1acd7183bc30` |
| alias that selects the mode | `usr/bin/msc-player` → `media-player` | (symlink; **`jukebox-player` is absent**) |
| MMS server (DB server side, no indexer) | `usr/bin/mms` | `6fc6c39f1369058c36814db4620cd31bc3bbc490ad2610de0ce407e953f54a76` |
| udev device monitor (launches `msc-player`…) | `usr/bin/mms-device-monitor` | (not needed for this lane) |
| CAS schema/writer plugin (DDL, `class 0x100`) | `usr/lib/libcas-mms-plugin.so` | `93900ddf93a3cb674ac02f23fd2e44882c99dc4aa7945bb6b0d89555f0492f76` |
| CAS reader | `usr/lib/libcas-mms.so` | `4eddc071cf16a874cfe40268dd1cec00a42feddb6197e6299fb3697e21c19582` |
| in-process reader used by MediaApp | `usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so` | `8407816c2be8c67a25e6accee93bf69c8025aa6617e66c11272c5e45e1614c98` |
| MMS config | `etc/mms.conf` | `45de17faa7b9064dfec6e5b2900b0d586bb3683171a096532998f52026d718dc` |

All SHA-256 values were re-computed in this worktree against the read-only
firmware tree and match `notes/re/media-mock-contract-2026-12-07.md` §1.

**Address convention:** `media-player` is a PIE executable, so all addresses
below are **file-virtual addresses** (`objdump`/`armdis` vocabulary), valid for
this exact file only. `libcas-mms-plugin.so` uses base **0x37b10000** (this file
differs from the 0x37ac0000 base used for `libcas-mms.so`).

### 1.2 Why it is `media-player`, not `mms` (four independent checks)

1. **`jukebox_path` readers.** Scanning every ELF in `usr/bin`, `usr/lib`, `lib`
   for the literal `jukebox_path` returns exactly two files:
   `usr/lib/libcas-mms-plugin.so` (config plumbing) and `usr/bin/media-player`
   (the indexer). `usr/bin/mms` does **not** contain it.
2. **Directory walking.** `mms` imports `fopen` and `nftw` but **no**
   `opendir`/`readdir*`; its single `nftw` call site is at `0x3d348`.
   `media-player` imports `opendir` (stub `0xd894`) and `readdir_r`
   (stub `0xdb40`) and has the walker `list_dir` (`.rodata` name at `0x210a7`).
3. **The row-writing SQL.** `media-player` `.rodata` carries the indexer's own
   statements, none of which appear in `mms`:

   ```text
   0x211dd  %s:Path too long, skipping directory path=%s, dirname=%s
   0x212b8  %s:failed to insert '%s' in basic_track_data table: %d
   0x212ef  %s:max depth reached
   0x21304  SELECT track_id,directory,filename FROM basic_track_data NATURAL JOIN directorys WHERE class = %d AND track_id NOT in (SELECT track_id FROM %s) ORDER BY directory
   0x21933  %s:Device contains no supported file formats
   ```

4. **The mode strings.** `media-player` `.rodata`:

   ```text
   0x1cd65  Jukebox Player
   0x1cdd6  jukebox-player          <- argv[0] alias selecting Jukebox mode
   0x1ceaf  jukebox
   0x1cf7c  jukebox_path            <- the tree root
   0x1d068  mms_rw_dir              <- where the DB lives
   0x1d36a  product_audio_filetypes <- what counts as indexable audio
   ```

   and it refuses to run under any other name:
   `0x1cdfb "ERROR:media-player:%s:Process started with an incorrect name: '%s', exiting..."`.

### 1.3 The indexing pipeline (function names from `.rodata`, addresses pinned)

`media-player` is stripped, so names come from its own `.rodata` string table
(one per function, the usual Continental logging idiom). The metadata thread is:

| `.rodata` name | offset | role |
|---|---|---|
| `media_sync` | `0x214f2` | thread entry |
| `media_sync_thread` | `0x210bd` | state machine (`%s:Entering state %s(%d)` at `0x21553`) |
| `list_dir` | `0x210a7` | `opendir`/`readdir_r` walker, depth-limited by `max_folder_depth` |
| `diff_dbs` | `0x210cf` | added/removed diff against the previous DB |
| `get_extended_metadata` | `0x210a7`-adjacent table | per-file tag/artwork enrichment |
| `spawn_metadata_thread` | `0x21088` | starts the thread on a sync request |
| `get_metadata_from_file` | `0x22180` | reads tags from the file itself |

DB handles are opened with the shipped `MMS_DB_open_database` at four call
sites — `0x17aec`, `0x17e50`, `0x1bb44`, `0x1bdc8` — and the scratch DB is
`/tmp/mms/%s/scratch.db` (`0x21621`), with `PRAGMA synchronous = OFF`
(`0x21608`) and a `BEGIN`/`COMMIT` per batch (`0x21119`/`0x21120`).

The sync states are logged as `%s:Entering state %s(%d)`; the run witness reads
those lines rather than guessing completion.

---

## 2. How `mms` relates to the jukebox device

### 2.1 `mms` is the D-Bus server, not the indexer

`mms` owns `com.contiautomotive.Multimedia` (`mms.service`
`BusName=com.contiautomotive.Multimedia`, `ExecStart=/usr/bin/mms`), answers
`Manager.ListDevices`, and owns the `<mms_rw_dir>/<device>.db` lifecycle for
**device settings and tracklists** (`%s/%s.db` at `0x7d6b5`, `%s/%s_audio_tracklist.tmp`
at `0x7d6dc`). It does not populate track rows from a directory tree.

### 2.2 `ListDevices` is served from `stored_device_settings`

`mms` answers `ListDevices` (`%s:DBus method called: ListDevices (%s)`, sig
`a(ssssiu)` at `0x7ceae`) out of the `stored_device_settings` table it creates
(`CREATE TABLE IF NOT EXISTS stored_device_settings … uuid, device_name,
device_type, sync_state, …` at `0x10a22`), keyed by `uuid`. A jukebox row
therefore needs **both** a device registration in `stored_device_settings` and
track rows in the same `<uuid>.db` — they are the same file.

### 2.3 The class dispatch (correction: the `0x800` path *does* fork)

`handleCreateCustomDevice` (`.rodata` `0x81f42`) masks the class (`and sb, r7,
0xf10` at `0x14e50`) and compares:

```text
0x14ebc  cmp r9, #0x10    ; beq 0x14ed0   -> class 0x10  : SPAWNABLE
0x14ec4  cmp r9, #0x800   ; beq 0x14fac   -> class 0x800 : RESIDENT family
0x14ecc  b   0x15028                        any other     -> "Invalid class %d" (0x8588f)
```

**`0x14fac` (the `0x800` path):**

```text
0x14fac  tst r0, #0x20000
0x14fb0  cmp r7, r0            ; device type vs 0x802
0x14fb4  bne 0x15028           ; not 0x802 -> "Invalid plugin type %s" (0x858a3)
0x14fb8  ... g_shell_parse_argv(args)      ; 0x14fc8
0x14fd8  beq 0x14ff4           ; scan argv for "-u"
0x15020  ldr r0,[r6,#264]; b 0x1532c        ; found -> take uuid
0x14ff0  b 0x15328 ...          ; not parsed -> strdup fallback
0x1532c  strdup(...) ; ... if (r6) goto 0x150f0
0x150f0  r8 = "ipod-player"     ; 0x8577c  <-- the argv[0] for BOTH classes
0x15104  fork()
0x15110  cmp r9, #0x10 ; bne 0x1514c
0x1511c  "%s -p %s -u %s %s"    ; class 0x10  child command line
0x1514c  "%s %s"                ; class 0x800 child command line
0x151a4  execvp(r8, argv)
```

So for the jukebox class `mms` **does fork**, but the child it runs is
`ipod-player` — the `r8` pointer is set only at the three setters
`0x150f0/0x150f8/0x15100` (`ipod-player`/`avutility-player`/`AvVoiceRecorder`),
and `0x150f0` is the one the jukebox path reaches. **`mms` never execs a jukebox
indexer**, and the argv[0] `ipod-player` under class `0x800` is itself a
question worth a runtime observation (it would be the shipped code's own answer
to "who is the resident local device's plugin").

**Consequences (all static, certain for these SHAs):**

* There is no `<mms> -p media-player -u jukebox` command line to observe; the
  indexer is not spawned by `mms`.
* Device type **`0x802`** is the value `mms` requires for the resident local
  device (`cmp r7, #0x802`). The earlier mock lane used `0x801`
  (`DeviceType_USB_MTP`) because it impersonated a USB device, not the store.
* Whatever starts the real indexer, it is not `mms`'s spawn dispatcher.

---

## 3. What starts the indexer — the open question, and the three honest answers

### 3.1 The negative

Searched exhaustively in this image:

| place | result |
|---|---|
| `usr/bin/jukebox-player` | **absent**; `usr/bin/msc-player` is a symlink to `media-player`, that is all |
| systemd `*.service`/`*.target`/`*.wants` under `etc/systemd` and `usr/lib/systemd` | no unit names `media-player`/`jukebox` |
| `etc/udev/rules.d/*` | `50-mount-mmc.rules` mounts `mmcblk*` under `/media/<label>`; nothing launches a player |
| D-Bus activation files | none for a player |
| `mms-device-monitor` | `main`/`spawner`/`launch_helper` with a table of `msc-player`,`mmc-player`,`dvd-player`,`ipod-player`,`cd-player` (`0xf6a1`–`0xf6ce`) and `%s:Unknown device type: %s (%d)` (`0xf6d8`); **no jukebox entry** |
| `mms` | §2.3 — the `0x800` path forks and execs **`ipod-player`**, not an indexer |
| every non-`.so` text file in the rootfs | `grep -rIl 'media-player\|jukebox-player\|JBOX'` returns **nothing** — no script names the binary |

**Observation (static, certain for the artifacts above):** within the shipped
rootfs tree, no mechanism starts `jukebox-player`. This is a statement about
the files in this image, **not** about a running system: a `/Data` or
factory-partition script, an OTA-delivered cron/timer, or a lifecycle request
from the node-state manager could start it on a real unit and none of those are
present in the firmware tree the emulator stages.

**Inference (not proof):** the Jukebox indexer is expected to run under the
`unfocussed`/resident model, started once at boot by something outside the
units present here, and to keep running as the resident local-library service.
The `mms` `0x800`-class child (`ipod-player`, §2.3) is a *different* device's
plugin, so it is not that starter.

### 3.2 The three ways to start it, in order of fidelity

| # | how | fidelity | what it proves | what it cannot prove |
|---|---|---|---|---|
| **S1** | Start the **shipped binary** `media-player` with `argv[0]=jukebox-player` (a guest-side `ln -s /usr/bin/media-player /tmp/nac/jukebox-player`, then exec it) as a resident child of the tile launcher. | **high** — same binary, same mode, same config, same DB writer. | the indexer really indexes the staged tree into a schema-v1 DB that the real reader opens. | that the car's own starter would have done it at this moment (the starter is not in the image). |
| **S2** | Make `mms` own the bus (stock unit, unmask) and register the jukebox as a `0x800/0x802` resident device via `CreateCustomDevice`, then start S1. | high for the *device list*, still S1 for the indexer. | the device row comes from stock `mms`, not a mock. | same as S1 for the indexer. |
| **S3** | Fake an indexer (write the DB from the host/a guest script). | **rejected** | nothing about the reader/writer contract. | — |

**This package preps S1 first** (it is the only step that can produce rows and
is fully within the "guest shim, opt-in, documented" rule — it runs the shipped
binary unmodified), with S2 as the follow-on for the device row. S3 is listed
only to name it as a fake render under G8/D8.

### 3.3 Why S1 is honest

The guest shim does **not** touch the indexer's logic: it creates an argv[0]
alias in `/tmp/nac/` (RAM), execs the shipped `media-player` from
`/usr/bin/media-player`, and lets it consult the unmodified `/etc/mms.conf`.
The only artificial part is *who started it* — and that is labelled in the run
plan and in `notes/media-stockwriter-run-2026-12-07.md` as the known gap.

`mms` must not be running the same DB at the same time as the indexer in a way
that fights over `stored_device_settings`; the run orders S1 before the Media
app launch and lets `mms` (S2) come up first only if the run opts into S2.

---

## 4. What the indexer reads

### 4.1 File types

`/etc/mms.conf` `[MMS]`:

```text
product_audio_filetypes=mp3|mp2|ogg|wav|wma|aac|m4a|m4b
product_img_filetypes=jpg|jpeg|bmp|png|gif
product_playlist_filetypes=pls|m3u|asx|wpl
max_folder_depth=7
max_archived_audio=5000
```

A file is indexed only if its extension is in the matching list; the '
`%s:Device contains no supported file formats` marker (`0x21933`) is the
"nothing matched" path. `video_enabled` gates video independently
(`0x1d395`, `0x1d3a3`).

### 4.2 Metadata source

There is **no separate MMS metadata file format**. `media-player` reads tags
from the audio file itself (`get_metadata_from_file` `0x22180`,
`get_extended_metadata`) and writes:

* one `basic_track_data` row per file
  (`track_id, filename, directory_id, class, flags`), with **`class = 0x100`
  for audio** (`class & 0x100` view filter, plugin `0x10dcc`),
* one `audio_data` row with the tag-derived fields,
* `directorys` / `artists` / `albums` / `genres` / `composers` category rows,
* the tracklist rows registered through `MMS_DB_create_tracklist_view`,
  `MMS_DB_insert_tracklist_into_listing`, `MMS_DB_generate_db_tracklist`,
  `MMS_DB_populate_tracklist_from_class` (all in
  `libcas-mms-plugin.so`, imports at `0x18d0`–`0x1f21` of its `.rodata`).

So the fixture does not need sidecar files: **the audio files are the fixture's
own metadata**. WAV is the safest choice because it needs no encoder and its
`RIFF`/`LIST INFO` tags (`INAM`, `IART`, `IPRD`) are plain ASCII — an indexer
that reads tags from the file will find them, and one that only reads the file
name still gets a usable row.

### 4.3 Artwork

`max_album_art_size=5120`, `thumbnail_format=jpg`, `thumbnail_width/height=200`.
Artwork is optional for a row to exist; the fixture omits it so a missing
thumbnail cannot mask the row band.

---

## 5. The minimal fixture

### 5.1 Tree

```text
/media/datastore_rw/jukebox/
├── 01-fixture-artist/
│   ├── 01-fixture-track-one.wav     (0.5 s, 8 kHz mono PCM, LIST/INFO tags)
│   └── 02-fixture-track-two.wav
└── 02-fixture-artist/
    └── 03-fixture-track-three.wav
```

* three files in two directories — enough to make the list band non-trivial
  (no single-row degenerate case) and small enough to index in seconds;
* WAV/PCM at 8 kHz mono 16-bit, 0.5 s each ⇒ ~8 KiB per file, so the whole tree
  is under 30 KiB and travels in the initrd;
* extensions are in `product_audio_filetypes`;
* depth 2 is inside `max_folder_depth=7`.

### 5.2 Builder

`tools/media_jukebox_fixture.py` (new, this package) writes this tree from
pure Python (stdlib `wave` + `struct`) and a JSON manifest with per-file
SHA-256, so the guest staging step and the witness both pin the exact bytes.
It is **data only** — no DB is written; the DB must come from the real indexer.

### 5.3 Why not stage a DB directly

Staging `<id>.db` was the CAS-seed experiment and run3 proved the reader never
opens it. Staging a **tree** is the different experiment this branch exists to
run: the writer is the thing under test.

The launcher therefore **refuses to stage the prebuilt CAS fixture over the
device the indexer owns** (`NAC_MEDIA_CAS_FIXTURE_SKIP
reason=stock_writer_owns_db`): with `NAC_TILE_MEDIA_CAS=1` the observer still
arms the reader cross-check, but the `<uuid>.db` file is left absent so only
the real writer can create it. Without that guard, a run could "succeed" by
reading the file this package built — a fake under G8/D8.

---

## 6. Where the DB must land

`mms_rw_dir=/var/lib/mms` (`/etc/mms.conf`), created at boot by
`/etc/tmpfiles.d/mms.conf` (`d /var/lib/mms 0770 media media -`). The reader
formats `%s/%s.db` from `mms_rw_dir` and the device id; for the local store the
id the app passes is `jukebox` (the `MMSCasController::openDb` special case,
`libAfw…so` `0x875a4 jukebox` followed by the root regex `^(/media/[^/]+).*$`
at `0x875ac`).

**So the indexer must write `/var/lib/mms/jukebox.db`**, i.e. run with the
uuid `jukebox`. `media-player` takes `-u <uuid>`; the run passes `-u jukebox`
explicitly and the witness requires the DB file to appear at that exact path.

---

## 7. Accept line (fail-closed)

A rows claim needs **all** of:

```text
NAC_MMS_INDEX_READY tree=/media/datastore_rw/jukebox files=3 sha256=<pin>
NAC_MMS_INDEX_START pid=<n> bin=/usr/bin/media-player alias=jukebox-player uuid=jukebox
NAC_MMS_INDEX_DB path=/var/lib/mms/jukebox.db event=create|write bytes=<n>   (>=1)
NAC_MMS_INDEX_ROWS rows=<n> class=0x100 source=db                    (n >= 3)
NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db            (the reader opened it)
<row band pixels differ from the empty fixture capture>
```

Missing any line ⇒ **no-claim**, and the classifier says which one.

Note that `NAC_CAS_SEED open_req` alone is **not** sufficient here (unlike the
CAS-seed branch) because run3 showed the app can be alive with zero opens; the
indexer's own DB markers are what prove *who wrote the rows*.

---

## 8. Observation / inference / no-claim

**Observations (static, these SHAs, §1–§4):**

* `media-player` is the only binary that both reads `jukebox_path` and walks a
  directory into `basic_track_data` (§1.2).
* `mms` has no `jukebox_path`, no `opendir`/`readdir`, and no `jukebox-player`.
* `mms`'s `0x800`/`0x802` device class takes the resident path, but it forks and
  execs `ipod-player` — never a jukebox indexer (§2.3).
* `jukebox-player` does not exist in the image; no unit/udev/activation/D-Bus
  path starts `media-player` (§3.1).
* The indexer's formats come from `product_*_filetypes` and its metadata from
  the files themselves (§4).

**Inferences (not proof):**

* On the car, the indexer is started by a mechanism not present in this rootfs
  tree (a boot script, NSM lifecycle request, or `/Data` script).
* `-u jukebox` is the uuid the resident local device uses (consistent with the
  `openDb` special case, but the car's value is not observed).

**No-claim (this note):** everything about *runtime*: whether the indexer starts
and runs to completion under the emulator, whether it writes a schema the reader
accepts, whether the app then renders rows. Those are the run's questions.

---

## 9. Reproduce every pin (read-only)

```sh
R=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root

shasum -a 256 $R/usr/bin/media-player $R/usr/bin/mms \
  $R/usr/lib/libcas-mms.so $R/usr/lib/libcas-mms-plugin.so \
  $R/usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so $R/etc/mms.conf

# §1.2 the two jukebox_path readers, and mms NOT being one of them
grep -l jukebox_path $R/usr/lib/libcas-mms-plugin.so $R/usr/bin/media-player
strings -a $R/usr/bin/mms | grep -c jukebox_path          # 0

# §1.2 the walker is only in media-player
python3 tools/plt_map.py $R/usr/bin/media-player opendir    # 1 stub
python3 tools/plt_map.py $R/usr/bin/mms opendir             # "no PLT stub"

# §1.3 mode + pipeline strings
strings -a -t x $R/usr/bin/media-player | grep -E 'Jukebox Player|jukebox-player|jukebox_path|list_dir|media_sync|diff_dbs'

# §2.3 the class dispatch and the fork/execvp pair
python3 tools/armdis.py $R/usr/bin/mms 0x14ebc 0x14ed0
python3 tools/armdis.py $R/usr/bin/mms 0x15104 0x151a8
python3 tools/plt_map.py $R/usr/bin/mms execvp
python3 tools/plt_map.py $R/usr/bin/mms fork

# §3.1 the negative
ls -l $R/usr/bin/msc-player $R/usr/bin/jukebox-player     # second: No such file
grep -rl 'media-player\|jukebox' $R/etc/systemd $R/etc/udev $R/usr/lib/systemd

# §4 formats
grep -E 'product_.*filetypes|max_folder_depth' $R/etc/mms.conf
```

### 9.0 Symbol facts the observer relies on (checked, these SHAs)

The r2 observer interposes `stat`/`lstat` as well as `open`/`opendir`. On this
arm32 glibc 2.18 those names are **not** what the binary imports:

```sh
nm -D $R/usr/bin/media-player | grep -E 'xstat|statfs|opendir|open'
#   U __lxstat@GLIBC_2.4
#   U __xstat@GLIBC_2.4
#   U open@GLIBC_2.4
#   U opendir@GLIBC_2.4
#   U statfs@GLIBC_2.4
nm -D --defined-only $R/lib/libc.so.6 | grep -E ' (stat|stat64|lstat)@@'   # (none)
```

So the probe interposers are `__xstat`, `__lxstat` (and their `64` forms); the
plain `stat`/`lstat` spellings are kept for a libc that does export them.
`__errno_location@GLIBC_2.4` is exported, which is how the observer reports
the writer's own errno on a failed open.

### 9.1 Tooling note (`tools/plt_map.py`)

The existing `tools/find_plt_callers.py` cannot analyse these binaries: it
requires a `.rel.plt` whose `sh_link` indexes `.dynsym`, and `mms`/`media-player`
use a reverse-linked dynamic section list. Worse, the assumption
`entry N at .plt+8+N*12` is **wrong** for this toolchain, which emits a
5-instruction PLT0 — a scan built on that rule reported *1935* call sites for
`fork` in a binary that imports it once. `tools/plt_map.py` (new, this package)
takes the stub→symbol map from `objdump -d -j .plt` and scans `.text` for `BL`
targets equal to those stub addresses, so `fork` correctly reports 1 site and
`open` 3. Both tools are read-only.

---

## 10. Related notes

* `notes/re/media-mock-contract-2026-12-07.md` — the CAS reader contract, the
  corrected vtable, `jukebox` as the local id.
* `notes/media-open-trigger-run-2026-12-07.md` — the run that returned `never`
  and mandated this branch (§6).
* `notes/data-providers-2026-11-28.md` §"jukebox" — the earliest statement of
  the same idea (no runtime attempt was made then).

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
