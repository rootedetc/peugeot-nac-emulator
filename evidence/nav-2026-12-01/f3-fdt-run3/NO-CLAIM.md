# B5 nav FDT — run 3 (reproducibility discriminator) — 2026-12-01

`vehicle_tested=false`, `installable=false`. **No outcome A/B/C reached — no-claim.**

> **Superseded as a diagnosis:** the lead confirmed the cause as host state — the
> SD image was re-staged at 19:50 without a JBD2 journal. The image was restored
> from the boot bundle (`sha256 6c83c8b1…`) and
> `tools/check_rootfs_image.py` added to `tools/check_host.sh` (`main 2430c1e`).
> The re-run on the restored image is `../f3-fdt-run4/`. Kept because the
> measurements below (reproducible 3/3, random card id, intact-looking base)
> are what ruled out this lane.

Identical command to `../f3-fdt/`, started with 0 QEMU alive and slot 1 free:

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 \
SIX_TILES=nav SIX_EVIDENCE=$PWD/evidence/nav-2026-12-01/f3-fdt-run3 \
NAC_RT_NAV_FDT=1 NAC_RT_NAV_CANARY=1 NAC_RT_PROFILE_PROVIDER=1 \
SIX_BOOT_RETRIES=2 NAC_RT_SMP=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

## Result: the SD-mount fault is REPRODUCIBLE (3 of 3 clean-host boots)

Verbatim, `console-resource.log`:

```
mmcblk3: mmc0:1490 QEMU! 1.00 GiB
mmcblk3: unknown partition table
EXT4-fs (mmcblk3): error loading journal
mount: mounting /dev/mmcblk3 on /mnt/root failed: Invalid argument
/nac/enter-guest.sh: line 16: /mnt/root/bin/busybox: not found
```

No `NAC_ROOTFS_OK`, no `FDT_FIXTURE` marker, no `PREFLIGHT`, no `OWNED`. The
guest never entered, so NavKitApp never ran.

## Card identity — checked, does NOT discriminate

| boot | `mmcblk3: mmc0:<id> QEMU! 1.00 GiB` | result |
|---|---|---|
| `nav-rct-9` (2026-11-29, good) | `4567` | `EXT4-fs (mmcblk3): mounted filesystem with ordered data mode` |
| attempt 2 | `b85a` | unmounted |
| run 2 | `fca2` | unmounted |
| run 3 | `1490` | unmounted |

The identity string is random per boot (including on the good boot), so it is
**not** the discriminator — recorded here so the next agent does not chase it.

## What this settles

- **Not neighbour contention** (run 2 and run 3 had the host to themselves).
- **Not B8** — the master question is never even asked; the boot dies earlier.
- **Not the fixture/staging**, which is proven separately in `../f3-fdt/`
  (`NAC_FDT_FIXTURE_STAGED … bytes=1418 sha256=938369b8…`) on the one boot that
  did reach the guest.
- **Not an asset/host-check failure**: `sh tools/check_host.sh` = HOST CHECKS
  PASS and `python3 tools/check_assets.py --staged` = ASSETS OK.
- The host-side `rootfs-sd.img` is intact (2023 factory superblock, ext magic at
  0x438, clean, uncompressed, exact 1 GiB), and the base is opened
  `format=raw,snapshot=on`, so guest writes land in a host temp overlay.

A `blk`/SDHCI card-detection failure that is stable across three boots on a
healthy host, on a read-only base, is a **harness/host regression outside this
package** (candidate suspects: the card-identity emulation path used by the
`sd-bus`/`sd-card` wiring, or a stale QoS/host-level change — none proven here).
It blocks every guest-running lane in this checkout, not just B5.

## Next discriminating observation

Boot once with the SD slot the way the last good boot had it — `nav-rct-9`
(2026-11-29) shows `EXT4-fs (mmcblk3): mounted filesystem with ordered data
mode` on the same lane — and diff that run's QEMU argv against the current
`qemu_argv()` output (especially the `-drive`/`-device sd-card` pair and
`board-rt.dtb`), plus confirm the *same* `rootfs-sd.img` inode is used. The
emulated card identity string is random per boot (see table above) and does not
discriminate. Only after a boot reaches the guest can the three-outcome readout
(A `Open : file … does not exist` / B `No device code!` / C parsed) be taken.

## Housekeeping

Slot 1 released by the gate (rc=1); no QEMU left by this lane.
