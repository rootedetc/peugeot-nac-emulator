# Wave-5 content lanes, agent B report (2026-12-09)

**Agent:** `cl-b` · worktree `/private/tmp/nac-w5/cl-b` · branch `zeron/w5-cl-b`
(from `origin/main` `93723b83`) · slot **5** reused sequentially for all three
lanes · one QEMU at a time.
**Image (all three lanes):** `emulator-rt/images/rt.cpio.gz` sha256
`2e8006be2f1e11045b0c962613d293834ebaae2af1d192d4f306432a02ff688b`
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, this worktree).
**Fleet env per card §0:** `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G`, short `/tmp/w5` evidence
dirs. Post-B8 switch: `NAC_PROFILE_DET=1` prepended to every card command.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

Env forwarding audit before the lanes (`tools/env_forwarding_audit.py`, all 23
names used by the three cards): every one `forwarded:prefixed`,
`forwarded:verbatim` or `forwarded:verbatim diag-preamble`; **no inert knob**.

---

## L3 stock-writer r2 (slot 5, `/tmp/w5/msw-r2-5`) — NO-CLAIM

Evidence: `evidence/wave5-stockwriter-r2-2026-12-09/` (VERDICT.md, console,
summary, readout JSON, carousel/open/home PNGs).

Positive facts from the boot:

- `NAC_MASTER_WAIT owned=1 wait=33s attempt=1 pid=827 lived=0 comm=UIFwkMasterProc` (no B8 stall; no retry needed).
- `NAC_MEDIA_JUKEBOX_TREE_READY path=/media/datastore_rw/jukebox files=3 seen=3 dirs=2 tree_sha256=a6389e2f4a4966c4a815d894eb2fb93e55e60116f02b2e98801d40d3d173b059 src=/tmp/nac/assets/media-jukebox cwd=/ chroot_root=none`
- `NAC_MMS_INDEX_START pid=2752 alias=jukebox-player uuid=jukebox bin=/usr/bin/media-player args=-u jukebox db=/var/lib/mms/jukebox.db dbdir_ok=1 s1_gap=no_shipped_starter_in_image`
- `NAC_MMS_INDEX_DB event=done n=2 where=create path=/var/lib/mms/jukebox.db flags=131138 rc=0 errno=0` (writer DB create rc=0)
- `NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db id=jukebox`
- `NAC_MMS_INDEX_DB_MODE path=/var/lib/mms/jukebox.db writable=1 dir_writable=1`

Missing accept markers (the no-claim):

- `NAC_MMS_INDEX_ROWS rows=<n> class=0x100 source=db` — absent; **this tree's
  harness has no such marker** (grep over `emulator-rt/`: 0), and no DB snapshot
  was exported (`NAC_MEDIA_DB_EXPORT_OFF switch=unset`), so the row count is
  unmeasured.
- `NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db` — absent; the shipped reader
  never opened the DB.
- Writer completion: `chrNAC_MMS_INDEX_DONE db=/var/lib/mms/jukebox.db
  pid=2752 bytes=31744 sha256=135464642b90a748bc2ffa6e420e3f9bfb64e89fb383b28e880e53a3d3253920
  secs=120` — `secs=120` equals the full `NAC_TILE_MMS_INDEX_WAIT`; the wait loop
  breaks early only when the DB exists **and** the writer has exited, so the
  writer was still alive at the cap. The `chr` prefix is literal console bytes
  and defeats the classifier's `^NAC_MMS_INDEX_DONE` anchor.

Readout: `python3 tools/media_stockwriter_readout.py --console …` → rc=1,
`verdict: no-data`, next `the indexer opened the DB but never reported DONE (timed out?)`.

Det switch: `NAC_PROFILE_DET=1` was forwarded but is inert in this lane by
construction (`NAC_RT_AEC_DEBUG=0` → `NAC_RT_PROFILE_MOCK_AFW_REAL`; the profile
mock never starts, so no `NAC_RT_PROFILE_MOCK_DET` line). Master owned=1 anyway.

**Next discriminator:** rerun with `NAC_TILE_MEDIA_DB_EXPORT=1` and a larger
`NAC_TILE_MMS_INDEX_WAIT` (e.g. 300) to obtain the DB and count `class=0x100`
rows; if rows exist but the app still never opens the DB, go to the Media
open-trigger lane (card `no-reader` row), not another indexer run.
