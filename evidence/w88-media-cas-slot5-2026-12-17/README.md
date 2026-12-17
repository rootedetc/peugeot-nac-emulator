# W88 Slot 5 media CAS open witness (2026-12-17/18)

Gated run: `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 NAC_RT_STREAM_PARK=0
NAC_RT_SMP=1 NAC_ASSETS=/Users/marko/Documents/peugeot` (exact env in
`run.sh`). Diagnostic rt lane, `snapshot=on` (tools/qemu_rt3.py opens the
firmware SD image `format=raw,snapshot=on`; no instant-boot overlay env was
set). Rootfs SHA-256 before == after:
`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
(`rootfs-sha256-before.txt` / `rootfs-sha256-after.txt`). Slot 5 released on
exit; no QEMU from this run remains.

## What was run

Real chain, zero redirection (`NAC_RT_CAS_SEED_DB` unset everywhere):

- `NAC_RT_MMS_SERVICE=1` — the shipped `/usr/bin/mms` owns
  `com.contiautomotive.Multimedia` (`NAC_RT_MMS_SERVICE_NAME owned=1 wait=7s`).
- `NAC_TILE_MMS_MODE=jukebox` — the shipped indexer `/usr/bin/media-player`
  runs as `jukebox-player` over the staged WAV tree
  (`NAC_MEDIA_JUKEBOX_TREE_READY … files=3 seen=3`, tree_sha256 `a6389e2f…`).
- `NAC_TILE_MEDIA_CAS=1` — the shared knob that (after the W88 fix,
  `notes/re/media-mms-cas-open-2026-12-17.md`) preloads the
  observe-and-forward `libNacCasSeed.so` into MediaApp, **into the shipped
  mms** (`NAC_RT_MMS_SERVICE_CAS preload=1 lib=/tmp/nac/libNacCasSeed.so`)
  and **into the shipped indexer**
  (`NAC_MMS_JUKEBOX_CAS preload=1 lib=/tmp/nac/libNacCasSeed.so`).

## Result (console.log, media-open-trigger.json, summary.json)

- `NAC_CAS_SEED open_done n=1..3 path=/var/lib/mms/jukebox.db rc=0 clean=0
  effective=/var/lib/mms/jukebox.db redirect=0` — the real jukebox DB opened
  **rc=0, unredirected**, once by the shipped indexer (its own n=1..3) and
  once by the shipped mms daemon (its n=3, after its n=1/n=2
  `mms_settings.db` opens). `redirected_opens=0`, `malformed_opens=0`.
- Real mms answered `Manager.ListDevices` with the jukebox device
  (`string "jukebox" … int32 513`, `NAC_MMS_JUKEBOX_LISTED pid=4186
  attempt=8`).
- MediaApp opened with a real shipped frame (`open=true`, pixels=10712 above
  the 8000 threshold, `01-media-open.png`).
- Witness verdict `SIX MEDIA_OPEN_TRIGGER … "verdict": "open-at-launch"`,
  `first_effective_path=/var/lib/mms/jukebox.db`, `first_redirect=false`.
  The open first appears at the **launch** moment: indexing/registration
  opens the DB before the SOURCES click. The SOURCES (1170,672 app-local)
  and select (640,260) clicks were delivered and sampled; no *additional*
  open followed them (counts stay 4 across the cumulative samples).
- MediaApp's own exported log (`app-logs/media.log`) contains **zero**
  `NAC_CAS_SEED` lines: the app's in-process reader open
  (`MMSCasController::openDb`) remains dead code in this image, exactly as
  the static RE says. Every jukebox.db open came from the shipped mms /
  indexer chain.

## Honest limits

- Overall witness `pass=false`: the HOME return stayed fail-closed
  (`no new counted carousel requestShow after HOME`) — the pre-existing
  six-tile carousel/UserOn gate issue, a separate lane, not a media CAS
  failure. `home=false` is recorded, not claimed.
- **Browsing rows are NOT claimed.** The accept line proves the real DB was
  opened rc=0 unredirected by the shipped chain; row rendering still needs
  the 3-vs-7 pixel differential (contract §5.1-5). No row interposer was
  added.
- `vehicle_tested=false`, `installable=false`,
  `installability_verified=false`.
