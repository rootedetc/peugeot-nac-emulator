# Media CAS fixture — W6 reconciliation and the minimal opt-in seed (2026-12-06)

**Lane:** `zeron/orch-media-fidelity-terra` · **worktree** `orch-media-fidelity-terra`
· **scope:** offline reconciliation + implementation; **no QEMU, no payload
build, no runtime claim**.
**Honesty:** `vehicle_tested=false`, `installable=false`. No UI content is
claimed from a file; only a real runtime frame can do that.
**Inputs:** W6 run1 evidence on `zeron/orch-media-settings` @`93fdb0b`;
the static seed note on `zeron/orch-re-media-seed` @`2c17cf2`
(`notes/re/media-cas-seed-2026-12-06.md`, merged into this lane) and its
predecessor `notes/re/media-data-path-2026-12-04.md`.

---

## 0. Verdict

1. **W6 run1 is valid for what it claims, and only that.** The shipped Media
   and Settings apps rendered real frames in the combined lane
   (`pixels=10712` / `33786`, both `open=true`), and HOME was correctly
   rejected (`home_proof=host-focus-only (rejected)`). The Media frame is the
   real Media list page with an **empty library** (one `-` placeholder,
   `Sort: Artist`, `OPTIONS / List / SOURCES`). W6 proves the screen, not any
   library row.
2. **The W40 seed design is implementable as written** and is now wired as an
   opt-in, data-only seed: a schema-version-1 SQLite device DB built offline,
   staged at the recovered path at boot, and (optionally) an `LD_PRELOAD`
   observer that logs/redirects `MMS_DB_open_database`. Rows are still produced
   by the shipped `libcas-mms.so`; no row reader is reimplemented and no D-Bus
   member is faked.
3. **No runtime claim.** Whether the app opens the DB at launch, which device
   id it asks for, and whether the list renders the fixture rows are all
   **open**; §5 names the one run that decides them.

---

## 1. W6 run1 — what the evidence actually says

Source: `zeron/orch-media-settings` @`93fdb0b`, path
`evidence/media-settings-2026-12-06/orch-media-settings-run1/`.

| Fact | Media | Settings |
|---|---|---|
| `summary.json` open/home | `open=true`, `home=false` | `open=true`, `home=false` |
| content pixels / threshold | `10712` / `8000` | `33786` / `3000` |
| captured frame | nonblack `346603`, seq 14, sha `0b494f70…` | nonblack `369677`, seq 29, sha `ee7d3aab…` |
| PNG in evidence | `01-media-open.png`, sha256 `9cd7abf5…` | `02-settings-open.png`, sha256 `2caed33c…` |
| HOME verdict | `host-focus-only (rejected)` | `host-focus-only (rejected)` |

Console markers that matter (same run, `console-final*.log`):

```
NAC_MMS_PROVIDER_ENV mode=mock alias=unset diagenv=present
NAC_MMS_PROVIDER_START pid=3376 mode=mock
NAC_MMS_PROVIDER_READY name=com.contiautomotive.Multimedia secs=0
NAC_TILE_LUC_SET_APP_SKIPPED tile=media reason=no_unit
NAC_TILE_APP_LAUNCH tile=media pid=3382 port=5656 bin=/usr/bin/ovip/Media/MediaApp
NAC_TILE_APP_SHOW_SENT tile=media
```

**Visual check (this pass, not a new claim):** `01-media-open.png` is the real
shipped Media screen with an empty list. `02-settings-open.png` is the real
Settings primary panel showing `No profile`, `Audio settings`, `Turn off
screen`, `Deactivate profile` and the `Profile 1/2/3` tabs.

**Corrections to keep the claims honest:**

* The run **did not** capture `/tmp/nac-mms-mock.log`. "The app never calls the
  provider" is therefore **not** evidenced by W6; that statement belongs to the
  older `data-fleet` evidence (`a050e95`) and must be cited there.
* The run passed `NAC_RT_PCL_PROFILE_NAMES=1` **without**
  `NAC_RT_PCL_FIXTURE=1`, so `17-pcl-fixture.sh` printed
  `NAC_PCL_FIXTURE_SKIPPED`. The visible `No profile` is the shipped
  placeholder, **not** a test of the profile-name fixture (B9/Settings).
* Media and Settings HOME are unproven (rejected), so neither tile is a
  candidate for the D3 HOME claim from this run.

---

## 2. Static reconciliation with `zeron/orch-re-media-seed`

The seed note's pins were re-read on the read-only firmware this pass. All
hold (sha256 taken with `shasum -a 256`):

| artifact | sha256 | used for |
|---|---|---|
| `usr/lib/libcas-mms.so` | `4eddc071…7e21c19582` | defines `MMS_DB_open_database` @`0x37ac7018` (T), `MMS_DB_is_using_clean_metadata_ex` @`0x37ac6a20` |
| `usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so` | `8407816c…e1614c98` | 26 `MMS_DB*` undefined imports; `MMSCasController::openDb` calls open/attach/create-collation |
| `usr/lib/libcas-mms-plugin.so` | `93900ddf…f0492f76` | schema DDL templates |

Additional pins added by this implementation:

* `audio_combine_view` has **26** columns; the clean variant
  `clean_audio_combine_view` has **24** (no resolution/aspect columns, plus
  `match_level`, `provider_track_id`). Both are now asserted by tests.
* `MMS_DB_use_clean_metadata_ex(int enable, const char *device)` and
  `MMS_DB_is_using_clean_metadata_ex(sqlite3 *db)` (per-handle, global list).
  `MMSCasController::setCleanMetadata(const QString&, bool)` is the app-side
  caller. The observer logs the per-handle clean answer after each open.
* The tracklist view template is `CREATE VIEW IF NOT EXISTS %Q AS SELECT 1
  AS 'idx',track_id FROM basic_track_data WHERE class & %d ORDER BY
  LOWER(filename)`; `tracklist_listing` has
  `(id, table_name, tracklist_label, tracklist_id, class)` and the class
  selects the view.

Open items unchanged (no new static claim): the `openDb` trigger, the device
id the app passes, and clean-vs-basic metadata in the shipped config. The
fixture now covers **both** metadata paths so a single run can answer the third.
The clean table/view names are inferred mechanically from the shipped
`%s_data` / `%s_combine_view` / `%ss` templates (`%s` = `clean_audio`,
`clean_artist`, …); they were **not** observed in a runtime clean query, so a
run that reports `clean=1` must still confirm the shape before any row claim.

---

## 3. What was implemented

| File | Change |
|---|---|
| `tools/media_cas_fixture.py` | data-only builder/checker for the device DB: schema v1, audio `class=0x100`, `audio_combine_view`, `clean_*` path, `tracklist_listing` + `all_audio_tracklist`. Based on the `zeron/orch-media-path` @`98d3e24` tool; clean tables and contract checks added here. |
| `tools/prepare_rt.py` | `stage_media_cas_fixture()` writes `emulator-rt/guest/assets/media-cas/<device>.db` (7 rows by default) **before** the cpio is packed; `build_cas_seed()` builds the observer. |
| `emulator-rt/guest/services.d/50-media-cas-fixture.sh` | opt-in boot hook: copies the fixture to `/var/lib/mms/<device>.db`, refuses anything but a plain device id (never `mms_settings`), reports size/sha and a running `mms` writer. |
| `emulator-rt/guest/nac-tile-apps.sh` | Media-tile-only `libNacCasSeed.so` in `LD_PRELOAD` + `NAC_RT_CAS_SEED_DB`; marker `NAC_TILE_CAS_SEED`. |
| `emulator-rt/guest/hmi-start.sh` | persists `NAC_RT_MEDIA_CAS_{FIXTURE,DEVICE,DIR}` into `/tmp/nac-tile-diag.env` (the tile launch runs from the initramfs shell and does not inherit the boot env — same class of bug as `NAC_TILE_MMS_MODE`). |
| `emulator-rt/guest-src/nac_cas_seed.c` (+ `build_cas_seed.sh`) | interposes only `MMS_DB_open_database`: logs the requested path, redirects to the staged fixture, logs `open_rc` and the clean flag; never defines a row reader; never redirects the settings DB. |
| `tools/qemu_rt3.py` | forwards `NAC_RT_MEDIA_CAS_{FIXTURE,DEVICE,DIR,SRC,TRACKS}` (same failure class as `NAC_TILE_MMS_MODE`). |
| `tests/test_media_cas_fixture.py` | 28 offline tests: builder/schema/reader queries, opt-in wiring, host forwarding, launcher scoping, observer boundary, firmware sha pins (skip when the read-only rootfs is absent). |
| `.gitignore` | generated `emulator-rt/guest/assets/media-cas/` is not committed. |

Knobs (all opt-in; defaults are the recovered/local-store values):

| Knob | Default | Meaning |
|---|---|---|
| `NAC_RT_MEDIA_CAS_FIXTURE` | `0` | enable staging + the observer |
| `NAC_RT_MEDIA_CAS_DEVICE` | `jukebox` | device id (local-store special case) |
| `NAC_RT_MEDIA_CAS_DIR` | `/var/lib/mms` | `mms_rw_dir` from `/etc/mms.conf` |
| `NAC_RT_MEDIA_CAS_SRC` | `/tmp/nac/assets/media-cas/<id>.db` | build-time fixture location |
| `NAC_RT_MEDIA_CAS_TRACKS` | `7` | rows written at build time |

Markers: `NAC_MEDIA_CAS_FIXTURE_STAGED path=… device=… bytes=… sha256=…`,
`…_MISSING`, `…_REFUSED`, `…_WRITER`, and from the app:
`NAC_CAS_SEED open_req=… redirect=… seed=…` then
`NAC_CAS_SEED open_rc=… clean=0|1|-1` on stderr **and** `/dev/console`
(the `nac_runup_hold.c` dual-logger pattern, so a witness that tails only the
last app-log lines still sees it).

**Safety:** the only guest-side write is `/var/lib/mms/<device>.db` (plus
its directory) inside the guest,
which is the QEMU snapshot overlay (`format=raw,snapshot=on`); the base
`rootfs-sd.img` is never written. No QML/binary bytes change, no D-Bus member
is fabricated, no UI is drawn.

---

## 4. Offline verification (this pass)

```
python3 -m unittest tests.test_media_cas_fixture -v
  -> Ran 28 tests ... OK            (read-only firmware staged)
  -> Ran 28 tests ... OK (skipped=4) (no firmware in this worktree)
python3 tools/media_cas_fixture.py build --out /tmp/mcas-test.db --tracks 7
  -> NAC_MEDIA_CAS_FIXTURE_BUILT path=/tmp/mcas-test.db rows=7 version=1 sha256=…
sh -n 50-media-cas-fixture.sh / nac-tile-apps.sh / build_cas_seed.sh
python3 -m py_compile tools/media_cas_fixture.py tools/prepare_rt.py tools/qemu_rt3.py
clang -fsyntax-only -nostdlib -fPIC emulator-rt/guest-src/nac_cas_seed.c
```

**Not run:** `tools/prepare_rt.py` (payload build), the Zig cross-compile, and
QEMU. The interposer is **untested against the live app**; it is a labelled
shim, not evidence.

---

## 5. Next discriminating runtime test (one run)

Rebuild first (`check_host.sh` requires the packed launcher to match the tree),
then one media-only gated witness on a granted slot:

```sh
python3 tools/prepare_rt.py        # default 7 fixture rows
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<1|2|3> \
SIX_TILES=media SIX_EVIDENCE=$PWD/evidence/media-cas-2026-12-06/run1 \
NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_RT_MEDIA_CAS_FIXTURE=1 \
NAC_TILE_MMS_MODE=mock \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Read in this order (each line is a fact, not a verdict):

1. Build: `media-cas fixture staged: … rows=7 version=1 sha256=…`.
2. Boot: `NAC_MEDIA_CAS_FIXTURE_STAGED path=/var/lib/mms/jukebox.db …`.
3. Launch: `NAC_TILE_CAS_SEED tile=media preload=1 db=… state=present`.
4. App: `NAC_CAS_SEED open_req=<path> redirect=<path|none> seed=…` — this is
   the **in-process CAS open**, and it names the real device id.
5. App: `NAC_CAS_SEED open_rc=<int> clean=<0|1>` — `0` = the shipped reader
   opened the DB; `clean` selects the view the reader will use.
6. A new `01-media-open.png`. Only if it shows track rows (and step 4/5 are
   present) may the run claim “library rows from the fixture”. The W6 empty
   frame is the before/after baseline.

Decision table:

| Observation | Next action |
|---|---|
| no `NAC_CAS_SEED` line | `openDb` was not reached at launch. Click **SOURCES** (advertised device row) and re-check; do **not** claim rows from file existence. |
| `open_req=/var/lib/mms/<uuid>.db` | the app asks for another id; the redirect already covers it. Record the id and optionally set `NAC_RT_MEDIA_CAS_DEVICE=<uuid>` so the real path matches too. |
| `open_rc != 0` | read the rc (7 = null sqlite handle in the shipped function) and the directory/permission state; fix staging, not the reader. |
| `open_rc=0`, frame still empty, `clean=1` | the reader selected the clean views; extend the fixture's clean rows (they exist) or the app's browse query — never fabricate a reader. |
| `preload=0` | the payload has no `libNacCasSeed.so`; the build step did not run (`build_cas_seed`). |

---

## 6. Limits / no-claim

* No runtime evidence in this pass: no QEMU, no rebuild, no frame.
* The W40 open questions (open trigger, device id, clean mode) are **answered
  only by the §5 run**; the fixture merely makes all three observable in one
  boot.
* Playback is out of scope: the fixture supplies list metadata, not audio
  files or a working audio engine.
* `mms.service` is normally absent in this lane, but the hook reports a live
  `mms` writer instead of assuming it; if it is running, a sync may rewrite
  rows after the seed.
* W6 frame/PNG shas above are hashes of the committed evidence on the W6
  branch, not new captures.

`vehicle_tested=false`, `installable=false`.
