# L3 stock-writer r2b: B13 DB/log export rerun — NO-CLAIM

**Date:** 2026-12-09 · **Lane:** wave-5d L3 (slot 7) · **Branch:** `zeron/w5-fu-l3`
· **Worktree:** `/private/tmp/nac-w5/fu-l3` · **Base:** `origin/main` `439a5f17`
· **Image:** `emulator-rt/images/rt.cpio.gz` sha256
`ce5e37836f454f5df5cd76b28a7324ec3c77231eb9522dc973d3ced3a5f1e0e0`
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, one build in this worktree).
**Safety:** `vehicle_tested=false`, `installable=false`. One gated QEMU boot
through `tools/qemu_gate.sh`; snapshot lane; no firmware/NAND/eMMC/SWL write.

## Question

Does the shipped `media-player` indexer write rows into `/var/lib/mms/jukebox.db`
that the shipped Media app can serve? This rerun is the r2 rerun with the B13
export plumbing merged (`01a7ece2`): `NAC_TILE_MEDIA_DB_EXPORT=1`,
`NAC_TILE_MMS_INDEX_WAIT=300`.

## Command (verbatim, `$SLOT=7`)

```sh
cd /private/tmp/nac-w5/fu-l3 && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_STATUSLINE_FORCE=0 NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox NAC_TILE_MMS_INDEX_WAIT=300 NAC_TILE_MEDIA_DB_EXPORT=1 NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1 NAC_RT_DBUS_TRACE=1 SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 SIX_EVIDENCE=/tmp/w5/msw-r2-7 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

## Verdict: NO-CLAIM

DB **written** (bytes and sha256 measured in the guest), rows **not counted**
(no host snapshot; guest has no `sqlite3`), reader **did not open** the DB.
No accept marker set from `notes/log-export-2026-12-09.md` is complete.

### Exact marker lines (console line numbers, `console-final-end.log`)

```
634:NAC_MASTER_WAIT owned=1 wait=22s attempt=1 pid=823 lived=0 comm=UIFwkMasterProc
820:NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db id=jukebox
822:NAC_MEDIA_JUKEBOX_TREE_READY path=/media/datastore_rw/jukebox files=3 seen=3 dirs=2 tree_sha256=a6389e2f4a4966c4a815d894eb2fb93e55e60116f02b2e98801d40d3d173b059 src=/tmp/nac/assets/media-jukebox cwd=/ chroot_root=none
823:NAC_MMS_INDEX_DBDIR path=/var/lib/mms state=exists writable=1
825:NAC_MMS_INDEX_START pid=2650 alias=jukebox-player uuid=jukebox bin=/usr/bin/media-player args=-u jukebox db=/var/lib/mms/jukebox.db dbdir_ok=1 s1_gap=no_shipped_starter_in_image
914:NAC_MMS_INDEX_DONE db=/var/lib/mms/jukebox.db pid=2650 bytes=31744 sha256=5ae6883fae753cfc4b3bd41bff840565b13710fe1340e07e0df14f46365fb871 secs=300
915:NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=no-sqlite3 bytes=31744 path=/var/lib/mms/jukebox.db
917:NAC_MEDIA_DB_EXPORT_REFUSED name=jukebox.db reason=writer_alive pid=2650
920:NAC_TILE_CAS_SEED tile=media preload=1 db=/var/lib/mms/jukebox.db
923:NAC_TILE_APP_LAUNCH tile=media pid=3744 port=6156 bin=/usr/bin/ovip/Media/MediaApp
1618:SIX_GUEST_LOG_ABSENT name=nac-phone-mock.log path=/tmp/nac-phone-mock.log
1619:SIX_GUEST_LOG_ABSENT name=nac-wifi-mock.log path=/tmp/nac-wifi-mock.log
1620:SIX_GUEST_LOG_ABSENT name=nac-profile-mock.log path=/tmp/nac-profile-mock.log
```

Witness summary: `open=True` (10712 px, frame sha256 `bd73d53a…`), `home=False`
fail-closed (`no new counted carousel requestShow after HOME (base=1 after=1)`) —
expected on this card, which carries no SSW HOME chain; `SIX DONE pass=False`.
`NAC_MASTER_WAIT owned=1` → this is a content readout, not a B8 stall.

### What each finding means

1. **Writer ran and wrote the DB.** The WALK opened the 3-file tree
   (`files=3`), the DB was created/opened and journaled
   (`NAC_MMS_INDEX_DB event=open path=/var/lib/mms/jukebox.db`,
   `event=done … rc=0`), and at the wait cap the file was 31,744 bytes,
   sha256 `5ae6883f…`. Compare the earlier r2 (cl-b) run: 31,744 bytes,
   sha256 `13546464…` — same size, different content.
2. **`secs=300` is the wait cap, not a finish.** The next line proves the
   writer process was still alive: `NAC_MEDIA_DB_EXPORT_REFUSED
   reason=writer_alive pid=2650`. The export hook refuses a snapshot while
   the writer lives (half-written DB protection,
   `emulator-rt/guest/nac-tile-apps.sh:media_export_db`), so no
   `SIX_MEDIA_DB_BEGIN` frame was sent and `media-db.json` is
   `{"name": "jukebox.db", "ok": false, "reason": "no_frame", "verdict":
   "no-claim"}`; no `media-db/` directory exists.
3. **Guest row count unavailable.** `NAC_MMS_INDEX_ROWS rows=no-data
   class=0x100 source=no-sqlite3 bytes=31744` — the guest image carries no
   `sqlite3`. Host row count is also absent (no DB snapshot), so host-vs-guest
   agreement is **not measured**.
4. **Shipped reader never opened the DB.** The only CAS line is the preload
   announcement `NAC_TILE_CAS_SEED tile=media preload=1
   db=/var/lib/mms/jukebox.db`; there are **zero** `NAC_CAS_SEED open_req=` /
   `open_done` lines in the whole console, the `SIX_MMS_PROVIDER` block is
   empty (`SIX_MMS_PROVIDER` / `SIX_MMS_PROVIDER_END` back to back), and
   `NAC_MMS_PROVIDER_ENV mode=off alias=unset`. No visible-row or playback
   marker appears; the open frame is the usual 10,712-px Media screen.
5. **B13 export itself worked as designed.** The three mock logs do not exist
   in this lane and are recorded `absent` in `guest-artifacts.json` (nothing
   fabricated); the profile-stub counts are all 0 with `present: "0"`.

## Readout

```sh
python3 tools/media_stockwriter_readout.py \
    --console /tmp/w5/msw-r2-7/console-final-end.log
# MEDIA_STOCKWRITER {... "checks": {"indexer_finished": true, "reader_open_requested": false,
#   "reader_opened_db": false, "writer_opened_db": true, ...},
#   "db_rows": null, "reader_status": "none", "verdict": "no-data"}
# exit=1 ; next: "no DB snapshot was supplied; copy /var/lib/mms/<id>.db out and re-run with --db"
```

Caveat on the readout: its `indexer_finished=true` comes from the
`NAC_MMS_INDEX_DONE` line, but the REFUSED line in the same console shows that
the process was still alive at that moment. `DONE` at the cap is a measurement
of the file, not a completion claim.

## No-claim discriminators (next observations that would move this)

- **DB snapshot (primary):** the writer stays alive well past the cap (r2:
  alive at 120 s; r2b: alive at 300 s), so raising the wait is not the fix.
  A safe snapshot needs a reviewed change: export once the DB is quiescent
  (no `-journal`/`-wal` sidecar for N s) with an integrity read, or stop the
  indexer after quiescence before exporting. Until then `media-db.json` can
  only be `no_frame`.
- **Rows:** a host snapshot gives `rows_class_0x100`; the guest count needs
  `sqlite3` in the image (shipped-rootfs tool) or the exported copy.
- **Reader:** rows are not the gate for the open request seen here — the app
  never called `openDb` at all in this window. Per the L3 card's `no-reader`
  branch this is the media open-trigger lane: drive the Media UI to the
  jukebox source/list and watch for `NAC_CAS_SEED open_req`; also read why
  the MMS provider block is empty (`NAC_MMS_PROVIDER_ENV mode=off`).
- **HOME:** not this lane's subject; the card has no SSW chain, so
  `home=False` fail-closed is expected, not a finding about the DB.

## Evidence

`evidence/wave5-stockwriter-r2b-2026-12-09/`: `console-final-end.log`
(142,723 B), `summary.json`, `home-verdicts.json`, `media-db.json`,
`guest-artifacts.json`, `readout.txt` (readout output + `exit=1`),
`01-media-open.png`, `image-sha256.txt`.

## Limits

One boot. No DB snapshot, no row count, no reader open, no playback marker:
nothing here establishes that the DB contains the 3 fixture tracks or that the
Media app can serve them. A 31,744-byte SQLite file is evidence that the
shipped writer ran, not that rows of class `0x100` exist.
