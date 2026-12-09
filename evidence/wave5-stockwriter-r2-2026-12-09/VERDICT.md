# L3 stock-writer r2 — run verdict (2026-12-09, slot 5)

**Lane:** L3 of wave-5 content batch 5C (agent `cl-b`, worktree `/private/tmp/nac-w5/cl-b`,
branch `zeron/w5-cl-b`). **QEMU:** one boot through `tools/qemu_gate.sh`, slot 5.
**Image:** `emulator-rt/images/rt.cpio.gz` sha256 `2e8006be2f1e11045b0c962613d293834ebaae2af1d192d4f306432a02ff688b`
(rebuilt in this worktree with `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`).
**Honesty:** `vehicle_tested=false`, `installable=false`, `installability_verified=false`.

## Verdict: NO-CLAIM

The shipped writer started under its required argv[0] alias and its DB create
returned rc=0, but the writer was still alive when the 120 s wait expired, no
row count was ever produced or exported, and the shipped reader never opened the
DB. The card's accept set is therefore not met.

## Command (exact)

```sh
NAC_PROFILE_DET=1 NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G \
NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_STATUSLINE_FORCE=0 \
NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox NAC_TILE_MMS_INDEX_WAIT=120 NAC_TILE_MEDIA_CAS=1 \
NAC_TILE_STAT_SPY=1 NAC_RT_DBUS_TRACE=1 SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 \
SIX_EVIDENCE=/tmp/w5/msw-r2-5 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

## Accept markers (card §1 L3) vs this boot

| marker | this boot |
|---|---|
| `NAC_MMS_INDEX_READY tree=/media/datastore_rw/jukebox files=3 sha256=<pin>` | **partial: the tree line exists with another name** — `NAC_MEDIA_JUKEBOX_TREE_READY path=/media/datastore_rw/jukebox files=3 seen=3 dirs=2 tree_sha256=a6389e2f4a4966c4a815d894eb2fb93e55e60116f02b2e98801d40d3d173b059 src=/tmp/nac/assets/media-jukebox cwd=/ chroot_root=none` |
| `NAC_MMS_INDEX_START pid=<n> bin=/usr/bin/media-player alias=jukebox-player uuid=jukebox` | **PRESENT** — `NAC_MMS_INDEX_START pid=2752 alias=jukebox-player uuid=jukebox bin=/usr/bin/media-player args=-u jukebox db=/var/lib/mms/jukebox.db dbdir_ok=1 s1_gap=no_shipped_starter_in_image` |
| `NAC_MMS_INDEX_DB path=/var/lib/mms/jukebox.db event=create\|write bytes=<n>` (>=1) | **PRESENT for create rc=0** — `NAC_MMS_INDEX_DB event=done n=2 where=create path=/var/lib/mms/jukebox.db flags=131138 rc=0 errno=0`; no `write` event line |
| `NAC_MMS_INDEX_ROWS rows=<n> class=0x100 source=db` (n >= 3) | **ABSENT** — no such marker is produced by this tree's harness (see note) |
| `NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db` (reader opened it) | **ABSENT** — zero `NAC_CAS_SEED` lines |
| `NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db` | **PRESENT** — `NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db id=jukebox` |

Additional facts from the same boot:

- Master: `NAC_MASTER_WAIT owned=1 wait=33s attempt=1 pid=827 lived=0 comm=UIFwkMasterProc` (no B8 stall).
- Writer wait expired: `chrNAC_MMS_INDEX_DONE db=/var/lib/mms/jukebox.db pid=2752 bytes=31744 sha256=135464642b90a748bc2ffa6e420e3f9bfb64e89fb383b28e880e53a3d3253920 secs=120`
  (`secs=120` = the full `NAC_TILE_MMS_INDEX_WAIT`; the loop only breaks early when the DB exists **and** the writer has exited, so the writer was still alive at the cap).
- `NAC_MMS_INDEX_DB_MODE path=/var/lib/mms/jukebox.db writable=1 dir_writable=1`
- `NAC_MEDIA_DB_EXPORT_OFF switch=unset` → no DB snapshot reached the host; the row count cannot be read from this run.
- `NAC_PROFILE_DET=1` was forwarded but is **inert in this lane by construction**: `NAC_RT_AEC_DEBUG=0` prints `NAC_RT_PROFILE_MOCK_AFW_REAL` and the profile mock never starts, so no `NAC_RT_PROFILE_MOCK_DET` arm line exists. The master owned the name anyway.
- Media tile: open=True, frame 10,712 px; HOME no-claim (`no new counted carousel requestShow after HOME (base=1 after=1)`) — HOME is out of scope for L3.

## Readout

`python3 tools/media_stockwriter_readout.py --console console-final-end.log` → rc=1,
`"verdict": "no-data"`, `"next": "the indexer opened the DB but never reported DONE (timed out?)"`.
The classifier's `^NAC_MMS_INDEX_DONE` anchor misses the line because the console
prefixes it with the literal bytes `chr`; the line itself is present and quoted above.

## Next discriminator

1. Rerun the same lane with `NAC_TILE_MEDIA_DB_EXPORT=1` (the guest→host DB
   transport exists in this tree) **and** a larger `NAC_TILE_MMS_INDEX_WAIT`
   (e.g. 300) so the writer finishes before the snapshot. That yields the DB and
   a real `class=0x100` row count.
2. If rows exist but the app still never opens the DB (`NAC_CAS_SEED` absent),
   the next lane is the Media open-trigger lane, not another indexer run
   (card §1 L3 no-claim rows `no-reader`).
