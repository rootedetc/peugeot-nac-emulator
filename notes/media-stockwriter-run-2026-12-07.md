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
| observer | `emulator-rt/guest-src/nac_mms_index.c` | `NAC_MMS_INDEX_{DB,WALK,UNLINK,NO_REAL}` in the indexer process |
| observer build | `emulator-rt/guest-src/build_mms_index.sh` | `-nostdlib` guest ABI → `libNacMmsIndex.so` |
| launcher hook | `emulator-rt/guest/nac-tile-apps.sh` `stage_media_jukebox()` / `start_media_indexer()` | stage the tree, argv[0] alias, start the shipped binary, bounded wait |
| classifier | `tools/media_stockwriter_readout.py` | `MEDIA_STOCKWRITER {…}` verdict, fail-closed |
| evidence snapshot | `emulator-rt/guest/nac-evidence.sh` mode `media` | adds `SIX_MEDIA_INDEX*` (read-only) |
| tests | `tests/test_media_stockwriter.py` | 38 offline tests, no QEMU |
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
labelled here and must be repeated in any claim.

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

Replace `<slot>` (1..10). Ports shift 100 × (slot − 1); the witness derives
them from `qemu_slots.py`.

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M \
NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_STATUSLINE_FORCE=0 \
NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox NAC_TILE_MMS_INDEX_WAIT=120 \
NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1 NAC_TILE_DBUS_TRACE=1 \
SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 \
SIX_EVIDENCE=/tmp/nac-media-stockwriter-r1 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

**Knob notes**

* `NAC_TILE_MMS_INDEX=1` arms staging + the indexer + the observer. Off by
  default, so no other lane changes.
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

```sh
python3 tools/media_stockwriter_readout.py \
  --console /tmp/nac-media-stockwriter-r1/console.log \
  --json /tmp/nac-media-stockwriter-r1/media-stockwriter.json
```

The DB snapshot has to be copied out of the guest during the run (the
`screendump`/evidence step already collects `/tmp/nac-*` logs); add a
`busybox cp /var/lib/mms/jukebox.db /tmp/nac-media-stockwriter-r1/` via the
same mailbox if the witness does not do it. Without the copy the classifier
returns `no-data` and says so.

Read on the console / in `summary.json`:

```text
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
observer's build produces a guest-ABI `.so` exporting exactly the five
interposers and the formatter; the tree and library are inside `rt.cpio.gz`.

**Inference (not proof):** that `media-player` under the `jukebox-player` alias
will complete an index of this tree in a TCG guest within the bounded wait, and
that the DB it writes is the schema-1 layout the reader opens.

**No-claim:** everything about runtime — whether the indexer starts, whether it
finishes, whether it writes rows, whether the app then opens that DB. §1 is the
list of questions this run answers.

---

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
