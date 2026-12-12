# VUC sim + eMMC storage RE (Wave 60) — 2026-12-12

Scope: static RE of the shipped `ntw.ko` VUC interfaces and the
`/Data/mnt-wt` mount path, plus the QEMU-side `snapshot=on` story for the
emulator lane. No firmware bytes were modified; no QEMU run was needed for
this note.

## 1. Artifacts inspected (SHA-256)

| Artifact | SHA-256 |
|---|---|
| `lib/modules/3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56/kernel/oip/ntw.ko` | `e3ead07d05a05e85ac80d0756b207e3763c99653ba26935d232ce933be2b3a9f` |
| `emulator/images/board-orig.dtb` | `f4e59f998921a6b7ab6604f570205fedfa993d209c3bdd4af954e66daa54d3e4` |
| `emulator/images/board-rt.dtb` | `805fa06aaa16293f2c8f64ac1d5e6b5f7466d44fcf69e0902ac0f400b1217c52` |

(All paths relative to `firmware/w4-44.07.33.32/`.)

## 2. `vuc_sim` / VUC bus interfaces in `ntw.ko`

From strings in the shipped module (verified this turn):

- Exported symbols (via `__kstrtab_*`): `vuc_bus_type`, `vuc_dev_register`,
  `vuc_dev_unregister` — other in-tree drivers can register VUC devices
  against this bus.
- Built-in per-device structs referenced by name: `amp_vuc_dev`,
  `aud_vuc_dev`, `blu_vuc_dev`, `can_vuc_dev`, `canspy_vuc_dev`,
  `dab_vuc_dev`, `dabserv_vuc_dev`, … (the full `vucdev_*` set; see the
  26-entry inventory from the earlier RE pass).
- The RTP channel is registered as `rtpreg:/dev/vuc_can` — the userspace
  side of VUC telemetry is a FIFO/char path under `/dev/vuc_can`, framed as
  RTP (ECSPI + `GPIO4_IO5` framing per the prior RE pass).
- `vuc_sim` lifecycle strings: "Cannot create device!", "Created successfully
  the device", "Error allocating region", "Error adding cdev", "Read not
  supported on device", "Poll only supported for write operations" — i.e. the
  built-in simulator exposes char devices that accept **writes** (writes are
  copied into a buffer and echoed through the print path); there is no
  module-parameter activation string in the module — the sim devices are
  always registered by `ntw.ko` init.

Driver recipe (matches the prior RE pass, unchanged):

1. Boot with `ntw.ko` loaded (stock lane does this via the rootfs module
   load).
2. Write RTP-framed frames to `/dev/vuc_can` (or the per-device VUC node) to
   drive telemetry; reads come back on the same char device.
3. No `insmod` parameters were found for `vuc_sim` — activation is
   structural (module present ⇒ devices exist), not parametric.

## 3. `/Data/mnt-wt` mount mechanics (shipped units)

From `usr/lib/systemd/system/` of the NAND rootfs:

- `Data-mnt-wt.mount`: `What=/dev/persist`, `Where=/Data/mnt-wt`,
  `DefaultDependencies=no`, `ConditionPathExists=/dev/persist`,
  `After=`/`Requires=local-fs-pre.target`, `OnFailure=phm-mpck.service`.
  ⇒ the unit is a no-op unless `/dev/persist` exists.
- `Data-mnt-wt.service`: `Type=oneshot`, `RemainAfterExit=yes`,
  `ExecStart=/usr/bin/poll-for-path 50 /run/data_mnt_wt_mounted`; wanted by
  `local-fs.target` and required by `Data-mnt\x2dwt.mount`. ⇒ early-init is
  expected to create `/run/data_mnt_wt_mounted` once the backing store is
  ready.
- `fstab` in the NAND rootfs is **empty** — mounting is entirely driven by
  the unit above plus early-init, not by `fstab` entries.
- `Data-mnt-wt-public-efs.mount` layers an `ecryptfs` view at
  `/Data/mnt-wt/public/efs` over `/Data/mnt-wt/public/.efs`
  (`ecryptfs_sig=0b00000e00000000`, aes, key bytes 32) — emulator lanes can
  ignore this; it only matters if an app reads the encrypted side.

`/dev/persist` is the device-backed alias for the storage partition
(`mmcblk1p4` on the eMMC variant). The unit does not name the partition —
the mapping is created earlier in boot (early-init/udev); confirm the exact
creation site before relying on it (open item below).

## 4. QEMU lane recipe (`snapshot=on`)

To satisfy `Data-mnt-wt.mount` without touching the shipped images:

1. Serve a small raw "storage" disk from the emulator lane, e.g.
   `emulator-rt/storage/mnt-wt.img` (created once with `dd if=/dev/zero |
   truncate`, then optionally `mkfs.ext4` — ext4 matches the shipped
   `mount` usage).
2. Pass it to QEMU with `snapshot=on` so the shipped image never changes:
   `-drive file=emulator-rt/storage/mnt-wt.img,if=none,id=datamount,format=raw,snapshot=on`
   plus a board `-device` (SD-card bus is the cheapest fit for the existing
   lane; the stock eMMC controller node is `usdhc3@02198000`, which the
   emulator DTB can expose as a plain SD/MMC slot).
3. Make the guest create `/dev/persist` for that device (a one-line udev
   rule or early-init shim under `emulator-rt/guest-src/`, documented and
   opt-in per the repo rules) so the stock mount unit activates on its own.
4. Do **not** add fstab entries — keep the shipped unit semantics intact.

DTSI side: the emulator lane keeps `usdhc3@02198000` disabled-or-absent
today (stock DTB has it `okay`; the emulator board files were built for the
NAND-only lane). Enabling the slot in `board-rt.dtb` is a DTB rebuild, not a
firmware-byte edit — verify the exact node offset from
`emulator/images/board-rt.dtb` before editing (open item below).

## 5. `usbotg` gadget findings

Not re-verified this turn: the `ci_hdrc` USB gadget path in the emulator DTB
is unchanged from the stock lane (gadget mode off; the USB-over-QEMU test
device lane from P1 does not use it). No changes proposed.

## 6. Open items (Wave 60)

1. Dump `dtc -I dtb -O dts emulator/images/board-rt.dtb` and record the
   `usdhc3`/`usbotg` node status verbatim in this note (replace §4/§5
   summaries with the exact snippet).
2. Confirm `/dev/persist` creation site (grep `early-init.sh`/udev rules in
   the NAND rootfs for `persist`) so the QEMU lane creates the right alias.
3. Decide whether `mmcblk1p4` geometry (start/length) needs to be replicated
   for any guest code that hardcodes offsets; if yes, extract it from the
   eMMC-variant dump and record here.
4. Wire the `snapshot=on` storage drive into `run-real.sh` behind the
   existing lane flags; keep the shipped mount unit untouched.
