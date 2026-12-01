# B5 nav FDT fixture — run 2026-12-01 (f3-nav-fdt, slot 1)

`vehicle_tested=false`, `installable=false`. **No outcome A/B/C reached — no-claim.**

## Command (through the gate, slot pinned)

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 \
SIX_TILES=nav SIX_EVIDENCE=$PWD/evidence/nav-2026-12-01/f3-fdt \
NAC_RT_NAV_FDT=1 NAC_RT_NAV_CANARY=1 NAC_RT_PROFILE_PROVIDER=1 \
SIX_BOOT_RETRIES=2 NAC_RT_SMP=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Payload: full `NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py` (rc=0,
`rt.cpio.gz` 49,666,813 bytes). Fixture confirmed inside the packed payload
(`nac/nav/emulator-fdt.txt` present) and `tools/nav_fdt_fixture.py --check` = PASS.

## What IS proved (this run)

**Staging works end to end.** The guest hook ran and the fixture landed in the
shipped working folder — verbatim, attempt 1 console
(`console-resource.log`, i.e. `/tmp/nac-visible-iyqjm1g7/console.log`):

```
NAC_RT_SERVICE_HOOK 44-nav-fdt-fixture.sh
NAC_FDT_FIXTURE_STAGED path=/media/datastore_rw/nav/navengine/emulator-fdt.txt bytes=1418 sha256=938369b8148da895053c78deb4656a2daa7a1d86cff4b7a499366240a291de70
```

So the 1036-byte entry-cap fix holds (`NAC_RT_NAV_FDT*` rode the preamble; entry
line 703 bytes, `NAC_ROOTFS_OK` confirmed) and hypothesis "A = the file is not
staged" is the only one this run could have killed — it did not fire because the
tile never opened, not because the file was missing.

## Why no outcome was read (two attempts, both no-claim)

| attempt | evidence dir | tag | cause |
|---|---|---|---|
| 1 | `f3-fdt/` | `no-master` | carousel ready, but `SIX PREFLIGHT DEADLINE after 120s (probes=9, no OWNED)` — B8. Harness exit label says "entry line not accepted", which is **misleading**: the entry DID land (`NAC_RT_SERVICE_HOOK 44-nav-fdt-fixture.sh` ran, see above). |
| 2 | `f3-fdt-attempt2/` | `guest-exit` | rootfs SD did not mount: `mmcblk3: unknown partition table`, `EXT4-fs (mmcblk3): error loading journal`, `mount: mounting /dev/mmcblk3 on /mnt/root failed: Invalid argument`, then `/nac/enter-guest.sh: line 16: /mnt/root/bin/busybox: not found`. |

Neither `CTextFactoryDataTree::Open : file … does not exist` nor
`No device code! Gonna crash now!` appears anywhere in either console — NavKitApp
never started, so **outcome A/B/C is unread, not "C"**. Do not read the absence of
the crash text as success.

### Attempt-2 attribution — first hypothesis REFUTED

*First hypothesis (contended image):* the SD image carried mtime 19:50, inside
attempt 2's boot window, and another lane's QEMU was live. **Run 2 refuted it:**
with 0 QEMU alive and slot 1 free at start, the identical fault appeared again
(`mmcblk3: unknown partition table` → `error loading journal` → `mount … Invalid
argument`). So it is not neighbour contention and not the B8 master stall either
(no `PREFLIGHT`/`OWNED` probe ever ran: the guest never entered).

*What the host-side image actually says (checked, not guessed):*
`firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img` is **not rewritten** —
superblock is the 2023 factory one (`mkfs_time` 2023-08-21T12:58:18 UTC,
`wtime` 12:58:22), ext magic `53ef` at 0x438, clean, uncompressed, 1,073,741,824
bytes. The guest's writes go to a host temp overlay (`format=raw,snapshot=on`),
so a guest-mounted volume is discarded per boot and the base cannot be the dirty
copy. Only the file's *mtime* moved (birth 2026-11-21 23:53:56), and no QEMU was
booting at 19:50:55 — a copy/rsync-style rewrite of identical content fits the
evidence; a content corruption does not.

The earlier `cd ~/Downloads bundle` **failed** with `mmcblk3: unknown partition
table` too (carplay-stock-1/2/3 markers), so this symptom is not new in this
checkout. `sh tools/check_host.sh` = HOST CHECKS PASS and
`python3 tools/check_assets.py --staged` = ASSETS OK (both after the fact), so no
asset check covers this fault.

**Status: RESOLVED (host state).** The lead restored the pristine SD image
(`sha256 6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`) and
added `tools/check_rootfs_image.py` to `tools/check_host.sh` (`main 2430c1e`).
Confirmed cause: a re-stage at 19:50 left the image **without a JBD2 journal**.
`python3 tools/check_rootfs_image.py` here now prints `ROOTFS_IMAGE_OK` with that
pinned sha256. The re-run is `../f3-fdt-run4/`. This fault was host state, not
this lane.

Also honest: `NAC_RT_SMP=1` was passed, which the spawn command did not ask for; it
is the fleet brief's multi-slot advice and costs boot time (160.9 s to carousel on
attempt 1), but it is a deviation from the given command and is recorded here.

## Next discriminating observation

Re-run the **identical** command at a quiet moment (no neighbour `prepare_rt`
build, single guest on the host, no concurrent SD-image writer) and read the nav
app's first lines in the per-tile app log. If it lands:

- `Open : file … does not exist` → A (staging/path), though staging is now proven
  separately, so an A here would mean NavKit's open path differs from
  `/media/datastore_rw/nav/navengine` (e.g. a relative or SD-root-relative path);
- `No device code! Gonna crash now!` → B (found, key did not bind) — next offline
  work is the line syntax, not more staging;
- neither → C (parsed): then record whether `/run/navkit` exists and whether the
  profile-provider hook connect happens.

## Follow-up runs (same command, clean host)

Because both failures above looked environmental (B8, then a suspected contended
SD image), further labelled attempts were made with 0 QEMU alive and slot 1 free
at start. Each keeps its own evidence dir and its own verdict:
`../f3-fdt-run2/` (SD mount fault again — refuted the contention hypothesis) and
`../f3-fdt-run3/` (reproducibility discriminator).

## Housekeeping

No QEMU and no gate lock left by this lane (my `qemu_gate.sh` exited with rc=1 and
released slot 1; remaining guards were other lanes').
