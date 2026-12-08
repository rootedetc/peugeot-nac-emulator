# Media stock-writer branch — run plan (2026-12-07)

**Lane:** G5/D5 media · worktree `fleet-media-stockwriter` · branch
`zeron/fleet-media-stockwriter` · **offline prep only: this package built and
unit-tested the fixture, the observer, the launcher hook and the classifier; no
QEMU was run and no runtime claim is made here.** `vehicle_tested=false`,
`installable=false`, `installability_verified=false`.

**Static basis:** [`re/media-stockwriter-2026-12-07.md`](re/media-stockwriter-2026-12-07.md).
**Predecessor:** the open-trigger run returned verdict `never`
([`media-open-trigger-run-2026-12-07.md`](media-open-trigger-run-2026-12-07.md)
§6 fallback), so G5 moves from "seed the DB the app reads" to "let the shipped
indexer write the DB".

---

## 1. What this run decides

| | |
|---|---|
| **Primary accept line** | `NAC_MMS_INDEX_DONE …` with a class-0x100 row count ≥ 3 in the DB snapshot |
| **Reader cross-check** | `NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db` |
| **All present + rows ≥ 3** | `rows-written` → the writer half is proven; the next step is the row-band pixel differential |
| **Writer ran, rows = 0** | `no-rows` → the extension filter / walk is the problem, and the marker names which |
| **Writer never opened its DB** | `no-writer` → `mms_rw_dir` / `-u` / the media-player error lines |
| **Rows exist, app never opened** | `no-reader` → exactly the CAS-seed situation; the reader half stays missing |
| **Any required marker absent** | `no-data` → inconclusive; the classifier names the line |

No pixel, tile verdict or "Media works" claim comes out of this run. It answers
one question: **does the shipped indexer run and write a DB this image's schema
and reader accept?**

---

## 2. What this package ships

| piece | path | role |
|---|---|---|
| RE note | `notes/re/media-stockwriter-2026-12-07.md` | pins, addresses, the "no starter in this image" finding, S1–S3 |
| tree fixture | `tools/media_jukebox_fixture.py` | builds/verifies the 3-file / 2-dir WAV tree + manifest (data only) |
| observer | `emulator-rt/guest-src/nac_mms_index.c` | `NAC_MMS_INDEX_{DB,WALK,PATH,CHECK,UNLINK,NO_REAL}` in the indexer process |
| observer build | `emulator-rt/guest-src/build_mms_index.sh` | `-nostdlib` guest ABI → `libNacMmsIndex.so` |
| launcher hook | `emulator-rt/guest/nac-tile-apps.sh` `nac_payload_root()` / `nac_mms_rw_dir()` / `nac_ensure_dbdir()` / `stage_media_jukebox()` / `start_media_indexer()` | resolve the in-chroot payload root, stage the tree, create `mms_rw_dir`, argv[0] alias, start the shipped binary, bounded wait |
| classifier | `tools/media_stockwriter_readout.py` | `MEDIA_STOCKWRITER {…}` verdict, fail-closed, errno-aware |
| evidence snapshot | `emulator-rt/guest/nac-evidence.sh` mode `media` + `finish` | `SIX_MEDIA_INDEX*` (tree files, dbdir, walk result, stat probes, harness lines) + the indexer's own log |
| tests | `tests/test_media_stockwriter.py` | 57 offline tests, no QEMU (7 of them RUN the launcher functions on the host) |
| PLT tool | `tools/plt_map.py` | correct BL call-site scan for these PIE binaries |

**Honesty limits of the observer:** it never defines a row reader
(`MMS_DBs_get_track_info`, `MMS_DB_get_num_tracks`, `MMS_DB_browse`,
`MMS_DBs_get_total_basic_track_count` are all absent — asserted by a test); it
never redirects or rewrites a DB; every interposer calls the resolved real
function. Rows are counted on the **host** from a copy of the DB, so the count
does not depend on a guest-side reader this package could have faked.

**Honesty limit of the start (the known gap):** no shipped mechanism in this
image starts `jukebox-player` (§3.1 of the RE note). The launcher creates the
`argv[0]` alias in RAM and starts `/usr/bin/media-player` itself. The binary,
its config and everything it does are stock; **who started it is not.** That is
labelled here, in `NAC_MMS_INDEX_START … s1_gap=no_shipped_starter_in_image`,
and must be repeated in any claim.

---

## 2b. Run r1 (2026-12-07, slot 5) — what actually failed, and r2's fix

r1's console (`/tmp/nac-media-stockwriter-r1/console-final.log`) shows
`NAC_MEDIA_JUKEBOX_TREE_MISSING src=/nac/assets/media-jukebox`,
`NAC_MMS_INDEX_DB event=create … rc=-1` twice, no DB and no rows. Two harness
faults, not indexer behaviour:

1. **Fixture invisible to the indexer (chroot).** The tile launcher runs inside
   the guest chroot (`enter-guest-rt.sh`: `chroot /mnt/root /bin/sh …`), so its
   `/` is the firmware rootfs. The payload is packed at `/nac` and copied to
   `/tmp/nac` **in the initramfs**, so inside the chroot the payload is
   `/tmp/nac` (i.e. `/mnt/root/tmp/nac`) — `/nac` does not exist. r1 read its
   fixture from `/nac/assets/media-jukebox`, found nothing, staged nothing, and
   the indexer had no tree to walk. Fix: `nac_payload_root()` resolves the
   payload the way every other in-chroot hook does (`$NAC_DIR/../assets` =
   `/tmp/nac/assets`, then `/nac`, then the `/mnt/root/...` projections), logs
   the candidates it tried (`NAC_MEDIA_JUKEBOX_TREE_VIEW`,
   `…_TREE_MISSING` + `…_TREE_CANDIDATE`), and `stage_media_jukebox` re-reads
   the staged tree (`seen=`, `dirs=`) so "staged nowhere" and "staged where the
   writer cannot see" are different lines. `stage_media_cas` had the same bug
   and is fixed the same way.
2. **DB directory absent.** `/var/lib/mms` is created by
   `/etc/tmpfiles.d/mms.conf`, which only runs under stock systemd. The
   diagnostic lane mounts a fresh tmpfs on `/var` and never runs tmpfiles, so
   the directory did not exist and the writer's `open(O_CREAT)` on
   `/var/lib/mms/jukebox.db` could not succeed — this is r1's `create rc=-1`.
   Fix: `nac_mms_rw_dir()` reads `mms_rw_dir` from the stock `/etc/mms.conf`
   (falling back to `/var/lib/mms`), `nac_ensure_dbdir()` creates it (0770,
   the tmpfiles mode) before the start and logs
   `NAC_MMS_INDEX_DBDIR path=… state=created|exists|FAILED writable=0|1`; a
   failure aborts the start (`NAC_MMS_INDEX_DBDIR_FAIL`). The observer also
   prints `NAC_MMS_INDEX_CHECK event=dbdir exists=<0|1> errno=<e>` whenever the
   writer's DB open fails.

Both fixes are guest-filesystem staging only (a directory in the tmpfs overlay,
fixture bytes copied to the tree the writer already reads). No firmware rootfs
byte, QML file or binary is touched, and the guard that keeps
`stage_media_cas` from staging the indexer's own DB is unchanged.

**Observer/classifier additions (r2):** `WALK event=result … ok= errno=` for
the writer's own `opendir` of the tree, `DB event=done … rc= errno=` for every
open result, `PATH event=… kind=root|db|dbdir` for the stat probes the writer
makes (the guest's `stat` is `__xstat@GLIBC_2.4` — the plain `stat` symbol is
not exported by this libc — so all four spellings are interposed), and
`CHECK event=dbdir`. The classifier gains `no-dbdir` and `no-visible-tree`.

---

## 3. Build (host, once, before the run)

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

Expect these lines (record them in `COMMAND.txt` beside the run command):

```text
libNacMmsIndex built: …/emulator-rt/guest/libNacMmsIndex.so (6492 bytes)
NAC_MEDIA_JUKEBOX_TREE_PACKED path=…/emulator-rt/guest/assets/media-jukebox files=3 tree_sha256=a6389e2f4a4966c4
packed …/emulator-rt/images/rt.cpio.gz: … bytes
```

The tree and the library are then inside `rt.cpio.gz` at
`nac/assets/media-jukebox/` and `nac/libNacMmsIndex.so` (verified after the
build in this package).

---

## 4. The gated run (one command, slot placeholder)

**r2 (2026-12-07, after the fixes in §2b).** Replace `<slot>` (1..10). Build
first (§3). Ports shift 100 × (slot − 1); the witness derives them from
`qemu_slots.py`.

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_STATUSLINE_FORCE=0 NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox NAC_TILE_MMS_INDEX_WAIT=120 NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1 NAC_RT_DBUS_TRACE=1 SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 SIX_EVIDENCE=/tmp/nac-media-stockwriter-r2 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

**r1 (2026-12-07, slot 5) — superseded, kept for the record.** Same command
with `SIX_EVIDENCE=/tmp/nac-media-stockwriter-r1`; it produced
`NAC_MEDIA_JUKEBOX_TREE_MISSING` and `create rc=-1` (§2b).

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M \
NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_STATUSLINE_FORCE=0 \
NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox NAC_TILE_MMS_INDEX_WAIT=120 \
NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1 NAC_RT_DBUS_TRACE=1 \
SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 \
SIX_EVIDENCE=/tmp/nac-media-stockwriter-r1 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

**Knob notes**

* `NAC_TILE_MMS_INDEX=1` arms staging + the indexer + the observer. Off by
  default, so no other lane changes.
* `NAC_TILE_PAYLOAD_ROOT` / `NAC_TILE_MEDIA_JBX_SRC` / `NAC_TILE_MMS_CONF` are
  r2 escape hatches, normally left unset: the launcher resolves
  `/tmp/nac/assets` (the chroot copy of `/nac`) and the stock `/etc/mms.conf`
  itself.
* `NAC_TILE_MMS_MODE` is deliberately **not** set: with the stock writer on,
  the mock provider stands down (`NAC_MMS_PROVIDER_STANDDOWN`) rather than
  answer `ListDevices` for a device the real writer produced. To compare the
  two, add `NAC_MMS_MOCK_WITH_INDEX=1` and read both markers.
* `NAC_TILE_MEDIA_CAS=1` is what preloads `libNacCasSeed.so` **into the app**,
  so the reader cross-check is captured. It also stages the old
  `jukebox.db` fixture into `/var/lib/mms/` — which would overwrite the DB the
  indexer writes. The launcher therefore **skips staging the device the
  indexer owns** (`NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db`) and
  only keeps the observer armed. Check that line in the console: if
  `NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db` appears instead,
  the run is measuring the old fake DB and is `no-data`.

**Budget:** one boot. `start_media_indexer` waits at most
`NAC_TILE_MMS_INDEX_WAIT` (120 s) for the DB file, inside the media tile start,
which is inside `SIX_DEADLINE` (1500 s). Leave no QEMU and no slot lock; the
gate enforces both.

---

## 5. Readout (host, after the run)

The readout needs the verified DB copy and the console artifact the witness
actually dumped, so the one command set lives in §5a (the old
`$SIX_EVIDENCE/console.log` path here was wrong: the witness keeps the raw
capture in its temp run dir and copies it as `console-<tag>[-end].log`).

### 5a. DB snapshot transport (guest -> host)

`SIX_EVIDENCE` is a HOST path, so a guest `busybox cp` into it can never work
(the earlier wording here said to do that; it was wrong). The only guest->host
evidence channel in this lane is the serial console, so the DB rides it as
framed base64 with a per-chunk digest and a whole-file size/sha256 trailer:

* **Guest, opt-in:** add `NAC_TILE_MEDIA_DB_EXPORT=1` to the run command. The
  switch and its bounds are forwarded by qemu_rt3 and ride the short export
  preamble, exactly like `NAC_TILE_MMS_INDEX` (`/tmp/nac-tile-diag.env` is not
  involved). After the launcher's bounded wait, `media_export_db` re-checks
  /proc for the writer: a live writer refuses with
  `NAC_MEDIA_DB_EXPORT_REFUSED reason=writer_alive` (a zombie counts as dead,
  because `kill -0` keeps succeeding on it). Otherwise
  `emulator-rt/guest/nac-media-db-export.sh` reads the ONE named DB
  (`<mms_rw_dir>/<uuid>.db`, default `/var/lib/mms/jukebox.db`), never writes
  anything, and refuses (fail closed) on a symlink, a non-SQLite file, a hot
  `-wal`/`-journal`, or a size over the cap (`NAC_TILE_MEDIA_DB_EXPORT_MAX`,
  default 1 MiB). It emits two copies per chunk
  (`NAC_TILE_MEDIA_DB_EXPORT_COPIES`, default 2) so one corrupted console line
  is survivable.

  Limit, named not hidden: the launcher's bounded wait can expire while the
  writer is still alive, so a frame is a verified snapshot at the hook moment
  - it is NOT a claim that indexing finished. The hook refuses a live writer,
  and the readout's own DONE/rows markers decide completion.

* **Host, after the run:** `six_tile_witness.py` does not write
  `$SIX_EVIDENCE/console.log`; the raw serial capture lives in its temp run
  dir and is copied into `$SIX_EVIDENCE` as `console-<tag>.log` and
  `console-<tag>-end.log` (tag = final, guest-exit, stalled, …). Those are
  full copies of the serial log, not the bounded `SIX_*` text sections, so the
  DB frame is in them whole. `--console-dir` picks the newest `-end` copy
  (fallback: the newest `console-*.log`), so the recipe does not guess a tag.
  Reassembly then takes the LAST export attempt, requires every chunk, checks
  each chunk digest, the total size and sha256 (and the writer's own
  `NAC_MMS_INDEX_DONE sha256=` when that line is present), validates SQLite
  (`PRAGMA quick_check`) and only then writes the copy atomically. A
  truncated/aborted/refused frame is a `no-claim` and writes nothing.

```sh
EV=/tmp/nac-media-stockwriter-r2
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M \
NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_STATUSLINE_FORCE=0 NAC_RT_DBUS_TRACE=1 \
NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox NAC_TILE_MMS_INDEX_WAIT=120 \
NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1 NAC_TILE_MEDIA_DB_EXPORT=1 \
SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 \
SIX_EVIDENCE="$EV" \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py

# $EV holds console-<tag>[-end].log; select it and verify the DB copy.
python3 tools/media_db_transport.py --console-dir "$EV" \
  --out "$EV/media-jukebox.db" --json "$EV/media-db-transport.json"
CON=$(ls -t "$EV"/console-*.log 2>/dev/null | head -1)   # newest copy
python3 tools/media_stockwriter_readout.py \
  --console "$CON" --db "$EV/media-jukebox.db" \
  --json "$EV/media-stockwriter.json"
```

Without `--db` the classifier returns `no-data` and says so; a transport
`no-claim` is never turned into a row count.

Read on the console / in `summary.json`:

```text
MEDIA_DB_TRANSPORT {"ok": true, "verdict": "db-exported", "bytes": N, "sha256": "…"}
MEDIA_STOCKWRITER {"verdict": "…", "checks": {...}, "db_rows": N, "next": "…"}
SIX_MEDIA_INDEX_DB_FILE path=/var/lib/mms/jukebox.db size=… sha256=…
SIX_MEDIA_INDEX_TREE files=3
SIX_MEDIA_INDEX_MARK NAC_MMS_INDEX_DONE …
```

**Fail-closed cross-checks that must agree, else no-claim:**

* `NAC_TILE_MMS_INDEX tile=media preload=1` — an armed switch with
  `preload=0` means the library was not packed; a "no rows" result would then be
  about the missing tool, not the writer.
* `NAC_MEDIA_JUKEBOX_TREE_READY … files=3 tree_sha256=a6389e2f…` — the tree the
  guest staged is the one this package built.
* `NAC_MMS_INDEX_START … alias=jukebox-player uuid=jukebox` — the process was
  started under the right `argv[0]` with the right device id.

---

## 6. Known traps

1. **`argv[0]` is load-bearing.** `media-player` exits immediately with
   `Process started with an incorrect name` if it is not invoked as
   `jukebox-player` (or another player alias). The launcher makes the alias;
   if `NAC_MMS_INDEX_START` appears but there is no `NAC_MMS_INDEX_DB`, read
   `$work/mms-index.log` first — that error is the likely cause.
2. **`/var/lib/mms` must exist and be writable.** `/etc/tmpfiles.d/mms.conf`
   creates it (0770 media:media). If the boot does not run tmpfiles for it, the
   indexer cannot create the DB; the observer will show no `open` marker at all.
3. **`mms` may also touch the same DB.** If a run unmasks `mms.service` (S2),
   both processes open `/var/lib/mms/jukebox.db`; do not run S1 and S2 in the
   same boot for a rows claim — that is a different experiment.
4. **The tree must be walked as `/media/datastore_rw/jukebox`.** The marker
   requires that exact path; `stage_media_jukebox` writes there and the fixture
   root matches `MMSCasController::openDb`'s `^(/media/[^/]+).*$` root
   derivation (`libAfw…so` `0x875ac`).
5. **WAV tag parsing is not proven.** The indexer *may* fall back to file-name
   metadata; a row with a filename-derived title is still a real row from the
   real writer. Do not treat "tags not shown" as "no indexing".

---

## 7. Offline test result (this branch)

### r2 (2026-12-07, after §2b)

```text
$ python3 -m unittest tests.test_media_stockwriter -v
Ran 57 tests — OK

$ python3 tools/media_stockwriter_readout.py --self-test
self-test: 10/10 passed      (rows-written / no-reader / no-rows / no-writer /
                              no-data / no-claim / no-dbdir / no-visible-tree /
                              no-data-without-snapshot / marker format)
$ sh emulator-rt/guest-src/build_mms_index.sh
libNacMmsIndex built: …/guest/libNacMmsIndex.so (11216 bytes)
```

7 of the 57 tests **execute the real launcher functions** on the host
(`NAC_TILE_LIB_ONLY=1`, `/bin/busybox` shadowed by a PATH shim): the tree is
copied to the writer's root, a missing payload is named with its candidates,
`mms_rw_dir` comes from the config (not a literal), the DB directory is
created 0770 and a failure is fatal, and the chroot payload root resolves to
`$NAC_DIR/..`. A source-text assertion cannot catch a path mistake inside a
shell hook — run r1 is the proof of that.

### r1 (2026-12-07, before §2b)


```text
$ python3 -m unittest tests.test_media_stockwriter -v
Ran 38 tests — OK
$ python3 -m unittest tests.test_media_stockwriter tests.test_media_cas_fixture \
    tests.test_media_open_trigger tests.test_mms_provider_contract tests.test_diag_env
Ran 123 tests — OK
$ python3 -m unittest <all tests/test_*.py>
Ran 1159 tests — OK (9 skipped)
$ python3 tools/media_stockwriter_readout.py --self-test
self-test: 8/8 passed
$ NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py     # full build green
```

The observer's marker formatter is compiled natively from the real
`nac_mms_index.c` and its exact bytes are asserted, so a guest build cannot
drift from the text the classifier expects.

---

## 8. Observation vs inference vs no-claim

**Observation (offline, this package):** the tree fixture, observer, launcher
hook, evidence snapshot and classifier exist, build, and are unit-tested; the
observer's build produces a guest-ABI `.so` exporting exactly the interposers
and the formatter; the tree and library are inside `rt.cpio.gz`.

**Observation (r1 runtime, `/tmp/nac-media-stockwriter-r1/console-final.log`):**
the shipped binary started under the `jukebox-player` alias
(`NAC_MMS_INDEX_START pid=2722`), the observer was preloaded
(`NAC_TILE_MMS_INDEX tile=media preload=1`), the tree was **not** staged
(`NAC_MEDIA_JUKEBOX_TREE_MISSING src=/nac/assets/media-jukebox`), and the
writer's DB open did not succeed. Exactly which call failed is **not** proven
by r1: its console carries no result line, and its `rc=-1` lines are the
observer's attempt lines (a pair per call), not failures. r2 prints the result
line with errno for every attempt so this cannot recur.

**Full-suite note (r2 branch):** `python3 -m unittest discover -s tests -p
'test_*.py'` ran 1178 tests with **one error, in a lane this package does not
touch**: `test_instant_boot.TestFleetSlots.test_manifest_records_and_checks_the_slot`
opens `emulator-rt/images/rt.cpio.gz`, which a fresh worktree has not built
yet (it builds its own fixture and then asserts the payload exists). All
1177 other tests pass (10 skipped).

**Inference (not proof):** that the launcher's `/nac` path is the reason the
tree was missing (it is the only path the hook used, and `/nac` is the
initramfs path the chroot hides — §2b), and that the absent `/var/lib/mms`
is the reason the DB open failed (no tmpfiles runs in this lane; the directory
never appears in the r1 console).

**No-claim:** everything about runtime — whether the indexer starts, whether it
finishes, whether it writes rows, whether the app then opens that DB. §1 is the
list of questions this run answers. The S1 gap (no shipped starter for
`jukebox-player` in this image) is unchanged: any pass still rests on the
harness having started the stock binary itself.

---

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
