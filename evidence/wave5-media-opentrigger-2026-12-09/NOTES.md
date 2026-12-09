# Wave-5 media open-trigger - readout (2026-12-09)

Lane: `zeron/w5-fu2-l3o` @ `/private/tmp/nac-w5/fu2-l3o`, one gated boot on
slot 7. Image sha256
`ab026bdc28d78db7909f6c8de5c0e2aef17e25e98ee90af816b727223aaa9daa`.
`vehicle_tested=false`, `installable=false`.

## Verdict

**NO-CLAIM for rows / provider cross-checks; the marker answer is `never`: the
reader never issues the open.** `SIX MEDIA_OPEN_TRIGGER` verdict=`never`,
counts `{launch:0, sources:0, select:0}`; `NAC_CAS_SEED open_req` and
`open_done` are absent; `SIX_MEDIA_OPEN_CAS_SEED=0`, `SIX_MEDIA_OPEN_STAT_SPY=0`.
The CAS observer was loaded (`NAC_TILE_CAS_SEED tile=media preload=1
db=/var/lib/mms/jukebox.db`, `NAC_TILE_STAT_SPY_PRELOAD`), so this is not the
card's "preload missing -> inconclusive" case.

## Exact point the open dies

1. Master owned: `NAC_MASTER_WAIT owned=1 wait=25s attempt=1 pid=826`.
2. The shipped indexer wrote a real DB:
   `NAC_MMS_INDEX_START pid=2714 alias=jukebox-player uuid=jukebox
   bin=/usr/bin/media-player ... db=/var/lib/mms/jukebox.db dbdir_ok=1`
   then `NAC_MMS_INDEX_DB event=create ... rc=-1` / `event=done n=2
   where=create ... rc=6 errno=0` / `event=done n=2 rc=0 errno=0`, and
   `NAC_MMS_INDEX_DONE db=/var/lib/mms/jukebox.db pid=2714 bytes=31744
   sha256=a3fcf216b2f3b72ec0a7b426b0f72b100db52c69814ed743cc27e03a37242dbb
   secs=300` (wait cap hit; writer still alive at the export).
   `NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=no-sqlite3 bytes=31744`.
   `NAC_MEDIA_DB_EXPORT_REFUSED name=jukebox.db reason=writer_alive pid=2714`.
3. The mock provider is deliberately stood down in the combined run:
   `NAC_MMS_PROVIDER_STANDDOWN reason=stock_writer_index mode=mock`; the
   `SIX_MMS_PROVIDER` block is empty (no /tmp/nac-mms-mock.log).
   `NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db id=jukebox` (the
   writer's DB is the subject, not the fixture).
4. The reader (MediaApp, bridge pid 3809) issues only `ListDevices` on
   `com.contiautomotive.Multimedia.Manager`: 5x at launch, 1x after the
   SOURCES activation. After the per-device select click it issues **no**
   D-Bus member and **no** CAS open; its own log then shows the session
   teardown (`ReleaseName`, `sltStopSession`, `deallocateBroker`).
5. All six frame captures (open, moment1, moment2, moment3, home, final) are
   byte-identical PPM (`fb9f1f74...`): the UI never redrew through the
   SOURCES/select/HOME clicks. `NAC_TILE_APP_EXIT tile=media rc=0 secs=1265`.

So: the DB exists and the open observer is armed, but no request ever reaches
`MMS_DB_open_database` - the source/device select state machine never advances
to the CAS layer. This corroborates the static contract finding that nothing in
this build set calls `MMSCasController::openDb`.

## Frame

Media frame sha256 `ba1baa0dfdaef2de076bba0dc196e54fabf7965590ae9eb940268c4d3fb92245`,
whole-frame nonblack 346603 (1920x720), content region 10712 px (>= 8000
threshold). The summary's `open=false` is the final-capture effect of the
60-line app window losing `bridge_loaded`/`gl_swap` (open_verdict requires
pixels>=threshold AND both flags); the earlier capture printed
`SIX media open pixels=10712`. No crash lines; `SIX_HMI_CRASH` empty.

## Residual unknowns (no-claim)

- The ListDevices reply contents are not traced, so whether the app saw a
  device row or zero rows is undecided.
- The per-device select coordinate (640,260) is not pinned by evidence (the
  card's own caveat).
- Rows in jukebox.db were not counted (no sqlite3 in the guest; export refused
  because the writer was alive).
- HOME fail-closed (`base=1 after=1`, `inject_count=1`, command 36) - no SSW
  chain in this card; not this lane's subject.

## Files

`console-final-end.log` (full guest console), `driver.out` (host witness
output), `summary.json`, `media-open-trigger.json`, `home-verdicts.json`,
`media-db.json`, `guest-artifacts.json`, `app-logs/` (media.log, dbus watch,
hmi master), `01-media-open.png` (frame; PPMs are byte-identical and their
sha256s are in `frames.sha256`), `image.sha256`, `COMMAND.txt`.
