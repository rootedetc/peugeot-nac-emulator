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

### Attempt-2 attribution (honest, unproven)

`firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img` has mtime 19:50, inside
attempt 2's boot window, and this run shared the host with two other lane QEMUs
(one mine released, one a neighbour on slot 3 whose climate gate wrapper exited
about one minute after my run). A journal/partition-table read failure on a raw
1 GiB SD image is the signature of that image being written/replaced concurrently
by another lane's `prepare_rt`/boot prep. I did not observe the writer, so this is
a hypothesis, not a finding.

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

## Follow-up run on a clean host (same command, `f3-fdt-run2/`)

Because both failures above were environmental (B8, then a contended SD image),
one further labelled attempt was made with 0 QEMU alive and slot 1 free at
start. Its own evidence dir carries the verdict; see `../f3-fdt-run2/`.

## Housekeeping

No QEMU and no gate lock left by this lane (my `qemu_gate.sh` exited with rc=1 and
released slot 1; remaining guards were other lanes').
