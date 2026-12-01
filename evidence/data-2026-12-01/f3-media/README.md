# data-2026-12-01 / f3-media — run 2: NO-CLAIM (shared rootfs-sd.img has no usable journal)

**Lane:** `f3-media-b9` · **Slot:** 1 (`NAC_QEMU_SLOT_PREF=1`) · `NAC_RT_STREAM_PARK=0`
**Verdict:** `no-claim`. QEMU started and ran, but the guest never reached
userspace: the shipped SD image would not mount. No Media code ran, so this says
nothing about the provider. **This is a fleet-level breakage of a shared, read-only
input, not a Media result.**

## Command

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 NAC_TILE_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-2026-12-01/f3-media --secs 900
```

## Result (summary.json, verbatim values)

```json
"pass": false, "reason": "media_app_never_launched",
"app_launch": false, "app_show": false, "media_pixels": 0,
"provider_calls": 0, "provider_name_owned": false, "provider_ready": false,
"build_md5": "f8ff6db04d324083fbb017af2922bbf5",
"shipped_launcher_md5": null, "payload_carries_hook": false
```

The last three are the where-is-the-launcher probe. `shipped_launcher_md5: null`
is correct and expected here: **the guest never booted far enough to read
`/nac/`**, so the probe had nothing to hash. It must not be read as "the payload
lacks the hook" — `payload_carries_hook: false` is a fail-closed default, and the
offline check below proves the opposite.

## Where it stopped (console, verbatim)

```
[  504.379450] mmcblk3: mmc0:6692 QEMU! 1.00 GiB
[  504.405450]  mmcblk3: unknown partition table
[  505.647428] JBD2: no valid journal superblock found
[  505.647428] EXT4-fs (mmcblk3): error loading journal
mount: mounting /dev/mmcblk3 on /mnt/root failed: Invalid argument
/nac/enter-guest.sh: line 16: /mnt/root/bin/busybox: not found
```

`NAC_ROOTFS_OK` never appeared (0 occurrences), so `enter-guest.sh` could not
mount the rootfs, no service started, and the tile was never launched.

## The image fault (measured, not inferred)

`firmware/` is a **symlink to `/Users/marko/Documents/peugeot/firmware`, shared by
every worktree**, so this image is fleet-common, not per-lane.
`rootfs-sd.img`, 1 GiB, mtime 2026-12-01 19:50.

Parsed directly from the image (`tools/qemu_rt3.py` starts QEMU with
`snapshot=on`, so no run wrote it):

| field | value | meaning |
|---|---|---|
| superblock magic | `0xef53` | valid ext4 |
| block size | 4096 | |
| `s_feature_compat` | `0x3c` | **HAS_JOURNAL is SET** |
| `s_feature_incompat` | `0x242` | FILETYPE, EXTENTS, FLEX_BG |
| `s_inodes_count` | 100032 | 6 groups |
| group 0 `inode_table` | block 59 | readable; root inode 2 is a real directory |
| **`s_journal_inum`** | **8** | the inode the kernel reads for journal recovery |
| **inode 8** | **`mode=0o120777`, target `../bin/busybox`** | a *symlink*, not a journal |

A scan of **all 100,032 inodes across all 6 groups** for a block starting with
the JBD2 magic `0xc03b3998` returned **zero hits**. So the filesystem *advertises*
`HAS_JOURNAL` while carrying no JBD2 journal at all, and the inode the kernel
reads for it (`s_journal_inum = 8`) is a busybox symlink. That is exactly the
`JBD2: no valid journal superblock found` the kernel printed. The rest of the
filesystem looks intact (inode 2 is a directory at block 127754, block/inode
bitmaps present), so this is journal-specific, not general corruption.

Reproduce in one command (read-only, no QEMU):

```sh
python3 tools/diag_rootfs_journal.py \
  --json evidence/data-2026-12-01/f3-media/rootfs-journal-diag.json
# -> VERDICT: HAS_JOURNAL is advertised but NO JBD2 superblock exists ...
#    exit 1
```

The image is stable, not being written concurrently: sampled md5 over
superblock + spread blocks, 6 s apart, identical
(`164c8180db96c8470b8c59e3cf3e4707`).

## Not mine, and not local

Another lane booted the same image while this run was live and hit the identical
line (`/tmp/nac-visible-m1rvt31w/console.log`, `[557.130886] JBD2: no valid
journal superblock found`). Earlier same-day evidence mounted fine from this
image (`evidence/data-fleet-3/console-no-show.log:405`,
`[474.431680] EXT4-fs (mmcblk3): mounted filesystem`), so the image changed
between then and 19:50 today.

## What this run does establish

* The `UnboundLocalError` that killed data-fleet-4/5 **before QEMU** is fixed
  (`edbf080`): this run reached `QEMU pid 57859; diagnostic lane` and a real
  console, which those runs never did.
* The where-is-the-launcher probe is packed and reachable: the payload check
  passes offline against the exact image QEMU was given.
* The boot blocker is a shared input defect with a complete, measured cause.

## What this run does NOT establish

* Anything about the Media provider, `NAC_MMS_PROVIDER_ENV`, or IMediaServices.
  No guest userspace ran.

## Evidence

```
evidence/data-2026-12-01/f3-media/console-guest-exit.log     full console
evidence/data-2026-12-01/f3-media/markers-guest-exit.txt     same, line list
evidence/data-2026-12-01/f3-media/summary.json               fail-closed summary
evidence/data-2026-12-01/f3-media/srcprobe-guest-exit.txt    empty (never reached)
```

## Next command (after the image is fixed — see README-fleet)

```sh
python3 tools/check_payload_launcher.py   # must print OK first
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 NAC_TILE_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-2026-12-01/f3-media-run3 --secs 900
```

Read `NAC_MMS_PROVIDER_ENV mode=` first, then `NAC_TILE_SRCPROBE_HOOKS`, then
`NAC_MMS_MOCK_CALL member=`.

`vehicle_tested=false`, `installable=false`.
