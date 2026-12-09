# Wave-5 media open-trigger lane (L3 r2b follow-up) - 2026-12-09

**Lane:** `zeron/w5-fu2-l3o` · worktree `/private/tmp/nac-w5/fu2-l3o` ·
from `origin/main` `d9269a2a` · **one gated boot**, slot 7, evidence
`/tmp/w5/media-ot-7` · gate acquired slot 7, QEMU pid 38071, released with no
QEMU and no lock left.

**Safety:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No firmware/QML/binary byte was edited; the
only lane commit on top of main is a harness/evidence change (below).

---

## 0. Answer

**The reader never issues the open - `verdict=never`.** The shipped indexer
wrote a real `/var/lib/mms/jukebox.db` (31,744 B) and was still alive, the
`MMS_DB_open_database` observer and the `open` stat spy were both preloaded
into `MediaApp`, and yet no `open_req`/`open_done` (and no stat-spy open)
occurred at launch, after the SOURCES activation, or after the per-device
select click. The last reader action on `com.contiautomotive.Multimedia` is a
`ListDevices`; no per-device select member ever follows, and the frame never
changes. So the open does not die at the DB layer (nothing is refused there) -
the source/device select state machine never reaches the CAS layer. This
corroborates the static contract finding
(`notes/re/media-mock-contract-2026-12-07.md` §3) that nothing in this build
set calls `MMSCasController::openDb`.

The run is a **no-claim** for rows and for the provider cross-checks (§4).

---

## 1. Lane setup and the one harness commit

- `git worktree add /private/tmp/nac-w5/fu2-l3o -b zeron/w5-fu2-l3o
  origin/main`; gitignored `tools/zig` and `firmware` symlinked to the main
  checkout (fleet convention).
- B19 is present on main (`nac-evidence.sh app_logs_block`,
  `guest_artifact_export.export_app_logs`), **but B20 is not**: `finish()`
  still sent `nac-evidence.sh finish <current() or 'apps'>`, which after the
  single-tile loop would export `apps.log` although the boot ran media.
- **Lane commit `2df9de8b`** = `git cherry-pick -x 0588f04f` from
  `zeron/w5-b20-fix` ("finish exports the tile that ran, never the 'apps'
  fallback"). Harness/evidence only - it adds `SIX_APP_LOG_TILE` forwarding,
  tracks the tile that ran, and changes the guest evidence dump; no shipped
  app is touched. Tests on this tree: `tests.test_app_log_finish_tile` 6 OK;
  `tests.test_guest_artifact_export tests.test_b8_provider_evidence` 64 OK.
  The lead should merge `zeron/w5-b20-fix` separately; this lane only needed
  it so the media app log could be captured.

## 2. Build (host, once)

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (log `/tmp/w5/build-media-ot-7.log`):

```text
packed .../emulator-rt/images/rt.cpio.gz: 49,791,606 bytes
sha256 ab026bdc28d78db7909f6c8de5c0e2aef17e25e98ee90af816b727223aaa9daa
libNacCasSeed built: .../emulator-rt/guest/libNacCasSeed.so (4660 bytes)
NAC_MEDIA_CAS_FIXTURE_PACKED path=.../assets/media-cas/jukebox.db rows=7 sha256=5e31cc28eb536b75
NAC_MEDIA_JUKEBOX_TREE_PACKED path=.../assets/media-jukebox files=3 tree_sha256=a6389e2f4a4966c4
```

## 3. The run

Open-trigger card (`notes/media-open-trigger-run-2026-12-07.md` §4) with
`$SLOT=7`, `SIX_EVIDENCE=/tmp/w5/media-ot-7`, `NAC_PROFILE_DET=1`, the L3
knobs (`NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox
NAC_TILE_MMS_INDEX_WAIT=300 NAC_TILE_MEDIA_DB_EXPORT=1 NAC_TILE_MEDIA_CAS=1
NAC_RT_DBUS_TRACE=1`) and the B19 dump waits (`SIX_DUMP_WAIT=120
SIX_DUMP_RETRY_WAIT=60`). `NAC_RT_MEM=1G`, `NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=0`. Full line in
`evidence/wave5-media-opentrigger-2026-12-09/COMMAND.txt`.

Result: `run_rc=1`, `SIX RUN SUMMARY tile=media boot_time_s=114.4
master_owned=True ... pixels=10712 home_proof=fail-closed ... open=False
home=False`. No crash lines; the media app exited `rc=0 secs=1265`.

## 4. Markers (observation)

| what | marker |
|---|---|
| master | `NAC_MASTER_WAIT owned=1 wait=25s attempt=1 pid=826` |
| writer start | `NAC_MMS_INDEX_START pid=2714 alias=jukebox-player uuid=jukebox bin=/usr/bin/media-player args=-u jukebox db=/var/lib/mms/jukebox.db dbdir_ok=1` |
| writer DB | `NAC_MMS_INDEX_DB event=create ...` then `event=done n=2 where=create ... rc=6 errno=0`, `event=done n=2 rc=0 errno=0` |
| writer DONE | `NAC_MMS_INDEX_DONE db=/var/lib/mms/jukebox.db pid=2714 bytes=31744 sha256=a3fcf216b2f3b72ec0a7b426b0f72b100db52c69814ed743cc27e03a37242dbb secs=300` (wait cap; writer alive) |
| rows | `NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=no-sqlite3 bytes=31744 path=/var/lib/mms/jukebox.db` |
| DB export | `NAC_MEDIA_DB_EXPORT_REFUSED name=jukebox.db reason=writer_alive pid=2714`; `media-db.json` = `no_frame` |
| fixture | `NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db id=jukebox` |
| provider | `NAC_MMS_PROVIDER_STANDDOWN reason=stock_writer_index mode=mock`; `SIX_MMS_PROVIDER` block **empty** (no mock log) |
| CAS observer | `NAC_TILE_CAS_SEED tile=media preload=1 db=/var/lib/mms/jukebox.db`; `NAC_TILE_STAT_SPY_PRELOAD tile=media` |
| open | **zero** `NAC_CAS_SEED open_req` / `open_done`; `SIX_MEDIA_OPEN_CAS_SEED=0`, `SIX_MEDIA_OPEN_STAT_SPY=0` |
| trigger | `SIX MEDIA_OPEN_TRIGGER {"verdict": "never", "counts": {"launch": 0, "sources": 0, "select": 0}, ...}` |
| frame | sha256 `ba1baa0dfdaef2de076bba0dc196e54fabf7965590ae9eb940268c4d3fb92245`, nonblack 346603, content 10712 px |
| HOME | fail-closed: `base=1 after=1`, `inject_count=1`, command 36, reply ok (no SSW chain in this card) |

Reader-side app log (`app-logs/media.log`, B19 export, 18,231 B): `MediaApp`
bridge pid 3809; `ListDevices` x5 at launch (lines 20-24); one more
`ListDevices` right after the SOURCES injection (line 134); the select
injection reaches the window (`NAC_RT_INJECT ... via=focus vis=1 exp=1`) but
produces no D-Bus member and no CAS open; then `ReleaseName` /
`sltStopSession` / `deallocateBroker`. All six saved frames are byte-identical
PPM `fb9f1f74...` (`frames.sha256`), i.e. no redraw through SOURCES, select or
HOME.

## 5. Why the `never` is not the inconclusive case

The card makes a `never` inconclusive when `preload=1` is missing. Here both
observers are loaded. The remaining cross-check gaps are real and are the
no-claim: the mock is stood down by design in the combined writer+reader run,
so `NAC_MMS_MOCK_NAME_OWNED` cannot appear, and the `ListDevices` reply
contents are not traced - whether the app saw a device row or zero rows is
undecided. The select coordinate (640,260) is not pinned by evidence either
(the card's own caveat). Even with those unknowns, the reader-open question is
answered for the writer's DB: no open request ever reached the observer.

## 6. Next discriminators

1. Trace the `ListDevices` **reply** (or preload a reply logger on the
   `com.contiautomotive.Multimedia.Manager` client side) to decide whether the
   app ever has a device row; if zero, the open can never be triggered from the
   UI and the stock-writer branch needs a provider that answers `ListDevices`
   for the writer's DB (`NAC_MMS_MOCK_WITH_INDEX=1` exists for exactly that
   both-owners case).
2. If a row exists, pin the per-device row coordinate from a sources-list
   capture and re-run once; a select that produces a D-Bus member with no open
   is the stronger finding.
3. Row count of the writer DB needs a quiescence-based snapshot (raise-the-wait
   is not the fix) or a guest sqlite3; today `no-sqlite3` is the honest read.

## 7. Evidence

`evidence/wave5-media-opentrigger-2026-12-09/` (bounded, 584 KiB):
`NOTES.md`, `COMMAND.txt`, `console-final-end.log` (full guest console),
`driver.out`, `summary.json`, `media-open-trigger.json`, `home-verdicts.json`,
`media-db.json`, `guest-artifacts.json`, `app-logs/` (media.log, dbus watch,
hmi master), `01-media-open.png`, `frames.sha256`, `image.sha256`.

Image sha256 `ab026bdc28d78db7909f6c8de5c0e2aef17e25e98ee90af816b727223aaa9daa`.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
