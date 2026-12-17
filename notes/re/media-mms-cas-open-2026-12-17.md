# Media CAS open — which shipped process really opens /var/lib/mms/jukebox.db (2026-12-17)

**Lane:** G5/D5 media · worktree `w88-vibe-media-audio` · branch
`rootedetc/w88-vibe-media-audio` · **scope: offline static RE + harness fix.
No QEMU run is claimed in this file.** `vehicle_tested=false`,
`installable=false`, `installability_verified=false`.

**Why this note exists.** Every media open-trigger run so far (run3
2026-12-07, wave5 2026-12-09, Linux slot 3 2026-12-16) measured **no CAS
open** at launch/SOURCES/select, and the static RE
(`notes/re/media-mock-contract-2026-12-07.md` §3) found no caller of
`MMSCasController::openDb` in the Media binary set. The open question this
note answers is: **which shipped process actually opens
`/var/lib/mms/jukebox.db`, and why was that open invisible to the witness?**

---

## 0. Verdict in one page

| question | answer | evidence |
|---|---|---|
| Does MediaApp itself open the jukebox DB? | **No callable path in this image.** `MMSCasController::openDb` (0x37c32b48) is exported but has no BL caller, no literal reference and no vtable slot in any Media binary; the only in-file references to 0x37c32b48 in `libAfwMediaAppFrameworkService.so` are its `.dynsym` entry (file 0x6204) and its `.got` slot (file 0xa5550 = vaddr 0x37cbd550). Rootfs-wide `grep -rl _ZN13CasController16MMSCasController6openDbERK7QString usr/lib usr/bin` returns **only** `libAfwMediaAppFrameworkService.so`. | §1 |
| Who imports `MMS_DB_open_database` rootfs-wide? | `usr/lib/libcas-mms-plugin.so`, `usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so`, `usr/lib/libcas-mms.so`, **`usr/bin/media-player`**, **`usr/bin/mms`**, `usr/bin/ipod-player`. | §2 |
| Does the shipped `mms` daemon call it? | **Yes — four direct BL call sites** to `MMS_DB_open_database@plt` (stub 0xde74): **0xe990, 0x3782c, 0x3bf68, 0x40d08** (objdump -d on the pinned SHA-256 below). This is the server-side `<mms_rw_dir>/<device>.db` lifecycle (device settings / tracklists; stockwriter note §2.1–2.2). | §2 |
| Does the shipped indexer call it? | **Yes — four direct BL call sites** to `MMS_DB_open_database@plt` (stub 0xe0b0): **0x17aec, 0x17e50, 0x1bb44, 0x1bdc8** — exactly the sites pinned in `notes/re/media-stockwriter-2026-12-07.md` §1.2. | §2 |
| **Why was the real open invisible?** | The CAS observer `libNacCasSeed.so` was preloaded **only into the MediaApp tile process** (`NAC_TILE_MEDIA_CAS=1` in `nac-tile-apps.sh`). MediaApp never calls `MMS_DB_open_database` (dead openDb), while the processes that really open `/var/lib/mms/jukebox.db` — shipped `mms` (device registration/serve) and the shipped indexer `media-player` as `jukebox-player` — ran with **no observer at all** (`18-mms-service.sh` launched mms bare; `start_live_jukebox` launched the indexer with `env -i` and no LD_PRELOAD). | §3 |
| **Fix** | The shared `NAC_TILE_MEDIA_CAS=1` knob now also preloads the observe-and-forward `libNacCasSeed.so` into **(a)** the shipped `mms` launch in `emulator-rt/guest/services.d/18-mms-service.sh` and **(b)** the shipped indexer launch in `start_live_jukebox` (`emulator-rt/guest/nac-tile-apps.sh`), each logging `preload=1`/`preload=0 reason=knob-off`/`preload=0 … missing=1` either way. No new host-side knob: `NAC_TILE_MEDIA_CAS` is already forwarded verbatim by `tools/qemu_rt3.py`. The observer never redirects (`NAC_RT_CAS_SEED_DB` unset; the indexer launch uses `env -i`) and never defines a row function. | §4 |

---

## 1. MediaApp's own open is dead code (re-verified 2026-12-17)

Pinned artifact (re-computed, matches the contract note §1):
`usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so`
SHA-256 `8407816c2be8c67a25e6accee93bf69c8025aa6617e66c11272c5e45e1614c98`.

- Little-endian scan for `0x37c32b48` (openDb) over the whole file: exactly
  two hits — file offset `0x6204` (`.dynsym`, the exported symbol's value)
  and `0xa5550` (`.got`, vaddr `0x37cbd550`, the GOT slot). **No `.text`
  literal, no vtable slot** (the `MMSCasController` vtable at 0x37cbbfa8 was
  dumped slot by slot; openDb appears nowhere in it).
- The `openDb` strings found in `.dynstr` of libAfw (0x78a2) and
  libMediaAppLogic (0x5a2c5) are parts of the mangled name
  `...13openDbAllowedEb` — not meta-object invocation strings.
- Rootfs-wide importer scan for the openDb mangled name: only libAfw itself.

This re-confirms the contract note §3 negative with one more scan (whole-file
literal + vtable dump + rootfs-wide importer grep). Consequence: **preloading
the observer into MediaApp can never see a jukebox DB open in this image.**

## 2. The real openers, pinned

`objdump -d` on the pinned artifacts (SHA-256 in the stockwriter note §1.1):

```
usr/bin/mms           (6fc6c39f1369058c36814db4620cd31bc3bbc490ad2610de0ce407e953f54a76)
  0000de74 <MMS_DB_open_database@plt>:
    e990:  bl 0xde74 <MMS_DB_open_database@plt>
    3782c: bl 0xde74 <MMS_DB_open_database@plt>
    3bf68: bl 0xde74 <MMS_DB_open_database@plt>
    40d08: bl 0xde74 <MMS_DB_open_database@plt>

usr/bin/media-player  (ef4780ed634e92e7f82d0656a9e0d89b4e0c997ec4d274ec141a1acd7183bc30)
  0000e0b0 <MMS_DB_open_database@plt>:
    17aec: bl 0xe0b0 <MMS_DB_open_database@plt>
    17e50: bl 0xe0b0 <MMS_DB_open_database@plt>
    1bb44: bl 0xe0b0 <MMS_DB_open_database@plt>
    1bdc8: bl 0xe0b0 <MMS_DB_open_database@plt>
```

`mms` imports 41 `MMS_DB*` symbols; its DB code is the server side
(`%s/%s.db` at 0x7d6b5, `stored_device_settings` keyed by uuid —
stockwriter note §2.1–2.2). When the indexer registers the jukebox device
(Plugin.Instance name ownership, watched via NameOwnerChanged) and when the
Media app's D-Bus calls touch that device, **mms opens
`/var/lib/mms/jukebox.db` itself**. Runtime corroboration that this chain
runs: `evidence/astra-mms-jukebox-2026-12-12-slot6/console-final.log` shows
the real `/usr/bin/mms` owning the bus (`NAC_RT_MMS_SERVICE_NAME owned=1`),
the indexer started (`NAC_MMS_JUKEBOX_START pid=3286`) and mms answering
`ListDevices` with the jukebox device (`string "jukebox" … int32 513`);
the Dec 16 Linux run observed the resulting 31,744-byte DB on disk.

## 3. The blocker, precisely

| process | opens jukebox.db? | observer preloaded? (before this fix) |
|---|---|---|
| MediaApp (tile) | no callable path (§1) | yes (`NAC_TILE_MEDIA_CAS=1`) |
| shipped `mms` | **yes, 4 call sites (§2)** | **no** — `18-mms-service.sh` launched it bare |
| shipped indexer (`media-player` as `jukebox-player`) | **yes, 4 call sites (§2)** | **no** — `start_live_jukebox` used `env -i` with no LD_PRELOAD (only `start_media_indexer`, the non-jukebox-mode path, preloaded `libNacMmsIndex.so`) |

So every "no CAS open measured" verdict so far is explained by **observer
placement**, not by absence of the open: the witness watched the one process
that never opens the DB and none of the processes that do.

## 4. The fix (opt-in, observe-and-forward, no shipped bytes touched)

- `emulator-rt/guest/services.d/18-mms-service.sh`: when
  `NAC_RT_MMS_SERVICE=1` **and** `NAC_TILE_MEDIA_CAS=1`, the mms launch
  carries `LD_PRELOAD=$nac_mms_cas_preload` (default lib
  `/tmp/nac/libNacCasSeed.so`, override `NAC_RT_MMS_CAS_SEED_LIB` for offline
  tests). Markers: `NAC_RT_MMS_SERVICE_CAS preload=1 lib=…` /
  `preload=0 reason=knob-off` / `preload=0 lib=… missing=1`. With the knob
  unset the launch is byte-identical to every earlier run (empty
  LD_PRELOAD, which glibc ignores).
- `emulator-rt/guest/nac-tile-apps.sh` `start_live_jukebox`: same knob
  preloads the observer into the indexer launch (`env -i …
  LD_PRELOAD="$jbx_cas_preload" "$player" -u jukebox`); `env -i` keeps
  `NAC_RT_CAS_SEED_DB` unset, so the indexer's open cannot be redirected.
  Markers: `NAC_MMS_JUKEBOX_CAS preload=1|0 …`.
- Offline regression tests: `tests/test_mms_service_optin.py`
  (`MmsCasSeedPreload`, behavioral: stub mms records its LD_PRELOAD) and
  `tests/test_media_stockwriter.py` (`LiveJukeboxCasPreload`, drives the real
  `start_live_jukebox` with stubs). 200 media/audio tests pass.

**Honesty limits.** The observer records the open *in the process that makes
it*; a marker from mms or the indexer proves that process opened the real
path with rc=0 and no redirection — it does not by itself prove MediaApp
rendered rows. Row/browse claims still need the pixel differential
(contract §5.1-5). Which moment (launch/SOURCES/select) the first open
appears in is decided by the witness's moment classifier, not by this note.

## 5. Reproduce (read-only)

```sh
R=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
objdump -d $R/usr/bin/mms          | grep -n 'MMS_DB_open_database@plt'
objdump -d $R/usr/bin/media-player | grep -n 'MMS_DB_open_database@plt'
objdump -T $R/usr/bin/mms          | grep -c MMS_DB
cd $R && grep -rl _ZN13CasController16MMSCasController6openDbERK7QString usr/lib usr/bin
cd $R && grep -rl MMS_DB_open_database usr/lib usr/bin
```

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
