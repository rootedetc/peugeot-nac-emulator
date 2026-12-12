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

(All paths relative to `firmware/w4-44.07.33.32/`. All three SHA-256s
re-verified 2026-12-12 against the shipped files; `ntw.ko` lives under
`unpacked/rootfs-nand/ubifs-root/` in this checkout.)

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

RTP framing facts (added 2026-12-12, `objdump -d` + symbol table of the
shipped module, no disassembler database):

- Field order in the frame is **SOF, FC, length, payload** — the parser
  trace strings fire in that order: `rtppars:sof value = 0x%x`,
  `rtppars:fc value = 0x%x`, `rtppars:length value = 0x%x`
  (`rtp_start_parser` @ 0x7fc0, symbol table).
- Parser buffer ceiling: `rtp_parser_buf` is **0x100 = 256 bytes**
  (`.bss` symbol size), and the parser's pull loop clamps each kfifo
  read to **512 bytes** (`cmp r4, #512` in `rtp_start_parser`).
- Admin channel: `rtpadm:Admin SYNC frame RTP_ADMIN_LEN 0x%02x
  RTP_SYNC_FRAME_OVIP<<5 0x%02x` — a dedicated SYNC frame exists and is
  built as `RTP_SYNC_FRAME_OVIP << 5` with an `RTP_ADMIN_LEN` length.
  **The numeric values of `RTP_SYNC_FRAME_OVIP`, `RTP_ADMIN_LEN`, the SOF
  byte and the FC bit semantics are NOT extracted** — the Ghidra provider
  was unavailable in this session (REA requires Ghidra ≥ 12.2, installed
  12.1.4) and only `rtp_start_parser` was disassembled with objdump; the
  field-decode site (where `sof value` is compared/printed) is a different
  function, not yet located. Open item §6.5.
- Sim-device user path (symbol table): `vuc_rtp_open_sim` (0x9260),
  `vuc_rtp_write_sim` (0x92fc), `vuc_rtp_read_sim` (0x92dc, "Read not
  supported on device"), `vuc_rtp_poll_sim` (0x92bc, "Poll only supported
  for write operations") — the `vuc_sim` char devices are write-only for
  userspace, writes land in the RTP pipeline via `rtp_transmit`.
- `tools/stock_persist_vuc.py` implements an encoder/validator for the
  verified part of this frame (SOF/FC/length header + payload, 256-byte
  parser buffer cap) and **refuses to guess the unverified SOF/FC
  constants**: they must be passed explicitly, and
  `frame_framing_report()` lists verified vs unverified facts so tests
  pin the honesty boundary.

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

`/dev/persist` is the device-backed alias for the storage partition. Its
creation site is **verified 2026-12-12** — it is a udev symlink, not a
kernel device node:

- Rule file: `/usr/lib/udev/rules.d/10-data-mount.rules` — shipped as three
  variant files (`10-data-mount.rules_{NAND-only,NAND_eMMC,eMMC-only}`); the
  `oip-ssw-pers-variant.sh` systemd generator (shipped in the
  `oip-ssw-imageio-swl` IPK, `usr/bin/oip-ssw-pers-variant.sh`) queries
  `oip-ssw-pers-imgorganizer -o dftallmedia` at first boot and copies the
  matching variant to `10-data-mount.rules`.
- **eMMC-only variant** (the variant that matches `rootfs-emmc.fsn`, which
  the emulator lane boots as `rootfs-sd.img`): matches
  `KERNEL=="mmcblk[0-9]p4", ATTRS{type}=="MMC"` and does
  `SYMLINK+="persist", ENV{PROVIDES_PERSIST_LINK}="true"` — i.e. on real
  eMMC hardware **`/dev/persist` → `/dev/mmcblk1p4`**, the first eMMC
  medium's GPT partition 4. It also creates `/dev/iio-starter` once (first
  `mmcblk[0-9]p4` with `ATTRS{type}=="MMC"`).
- **NAND variants** (`NAND-only`, `NAND_eMMC`): `KERNEL=="ubi0_17"` →
  `SYMLINK+="persist"` — on NAND systems `/dev/persist` → `/dev/ubi0_17`
  (UBI volume 17), matching `early-init.sh_NAND-only` which mounts
  `/dev/ubi0_17 /Data/mnt-wt` directly.
- `30-imageio-emmc.rules` (same directory) adds the aliases `/dev/emmc` →
  the `ATTRS{type}=="MMC"` `mmcblk[0-9]` device and `/dev/emmcp%n` for its
  partitions.
- Mount order on eMMC-only (verified in `usr/bin/early-init.sh_eMMC-only`):
  early-init itself mounts the persistency partition —
  `/bin/mount /dev/mmcblk1p4 /Data/mnt-wt -t ext4 -o rw,noatime,nodiratime`
  — then `touch /run/data_mnt_wt_mounted`. `Data-mnt\x2dwt.mount`
  (`What=/dev/persist`, `ConditionPathExists=/dev/persist`) is the
  systemd-path duplicate of the same mount; `Data-mnt-wt.service` only
  gates other units on the marker file. `pas-daemon.service`
  (`Wants=Data-mnt\x2dwt.automount`, `User=persist`) consumes the mount.

QEMU consequence (important): the emulator guest sees its rootfs card as
`/dev/mmcblk3` — an **SD** card (`ATTRS{type}` = `SD`, not `MMC`) with no
partition table — so the stock eMMC-only rule can never fire in the
emulator as-is, and a `usb-storage` medium (`/dev/sdX`, `NAC_RT_EXTRA_SD`)
does not match `KERNEL=="mmcblk[0-9]p4"` either. The genuine path is a
documented, opt-in guest-side udev shim (`emulator-rt/guest-src/`) that
adds the `SYMLINK+="persist"` alias for whichever block device carries the
persist filesystem — `tools/stock_persist_vuc.py udev-rule` emits it —
while the shipped `Data-mnt\x2dwt.mount` stays untouched.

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
3. Make the guest create `/dev/persist` for that device with a documented,
   opt-in udev shim under `emulator-rt/guest-src/` (generated by
   `tools/stock_persist_vuc.py udev-rule --device <dev>`) so the stock mount
   unit activates on its own. The stock eMMC-only rule cannot fire in QEMU
   (see §3: rootfs card is `ATTRS{type}=="SD"`, no partition table;
   `usb-storage` media don't match `mmcblk[0-9]p4`).
4. Do **not** add fstab entries — keep the shipped unit semantics intact.

Verified DTB facts (added 2026-12-12; `dtc -I dtb -O dts` on both files,
SHA-256s above re-verified; verbatim nodes):

`usdhc3` (`usdhc@02198000`) — **disabled in `board-rt.dtb`**, every other
property byte-identical:

```dts
/* board-orig.dtb (stock) */          /* board-rt.dtb (emulator) */
usdhc@02198000 {                      usdhc@02198000 {
        compatible = "fsl,imx6q-usdhc";       compatible = "fsl,imx6q-usdhc";
        reg = <0x2198000 0x4000>;             reg = <0x2198000 0x4000>;
        bus-width = <0x08>;                   bus-width = <0x04>;
        status = "okay";                      status = "disabled";
        ...                                   ...
};                                    };
```

Context: `usdhc1` (`usdhc@02190000`) flips `okay`→`disabled` too, and
`usdhc4` (`usdhc@0219c000`) flips `disabled`→`okay` (+`pinctrl-names`,
`pinctrl-0`, `non-removable`) — that is the slot carrying the rootfs card
(`mmcblk3` in the guest). All other `board-orig.dtb`→`board-rt.dtb`
differences are display/GPU/IPU/watchdog `nac-emulator,unimplemented`
stubbing, not storage. Note the stock aliases map both `mmc1` and `mmc2`
to `usdhc@02198000`. Enabling `usdhc3` in `board-rt.dtb` stays a DTB
rebuild (allowed), but the second-sd-card path is blocked by the
`sd-bus`-name collision documented in `tools/qemu_rt3.py` (every usdhc
child bus is literally `sd-bus`; an unqualified `-device sd-card` lands on
the rootfs controller), so the practical transport for the persist medium
remains `usb-storage` (`NAC_RT_EXTRA_SD`) or a guest-side device symlink.

## 4a. `mmcblk1p4` geometry (open item 3 — resolved 2026-12-12)

Decision: **no geometry (start/LBA/length) replication is needed** for the
persist lane, and none can be extracted from the shipped artifacts anyway:

- No sector offsets are hardcoded anywhere in the shipped boot path: every
  consumer references partitions by **device name only** — `mmcblk1p2` /
  `mmcblk1p3` (`early-init-storage.sh_*`), `mmcblk1p4` (persist,
  `early-init.sh_eMMC-only`), `mmcblk1p6` (eMMC initramfs
  `sbin/init-emmc`, `DEF_ROOT=mmcblk1p6`), `mmcblk1p8` (nav map,
  `media-nav.mount_eMMC-only`). The only `dd` uses in early-init scripts
  are commented-out whole-file read probes (`if=/media/...`), never raw
  partition offsets.
- The eMMC layout is created on the device at Initial Loading by ImageIO:
  `libssw-imageio.so` keeps its flash/image tables **on the medium**
  (`iioEmmcMediumHasTable`, "flash table image ID",
  `iioEmmcCheckWriteAddrIntern: overlap with image-ID` checks) and the
  per-medium DFT plugins (`usr/lib/imageio/libssw-imageio-dft-*.so`,
  ~4 KB each) are runtime stubs over `asDefFlashTable` /
  `asImageCacheTable` symbols filled at run time. Nothing in the shipped
  rootfs/IPKs records the persist partition's start or length.
- No partitioned-eMMC dump exists in this repo (the eMMC
  `rootfs-emmc.fsn` and the emulator `rootfs-sd.img` are bare ext4
  filesystems — MBR checked empty 2026-12-12 — not partitioned disks).
- Partition semantics per variant (verified from unit/script files): on
  **eMMC-only**, `p4` = persist (`/Data/mnt-wt`) and `p8` = nav map; on
  **NAND-eMMC**, `p4` = nav map (`media-nav.mount_NAND-eMMC` →
  `/media/nav`, see notes/re/nds-map-2026-11-28.md) and persist is UBI
  volume `ubi0_17` on NAND; both variants share `p2` = `/mnt/mmc_ovip`
  (ext4 ro) and `p3` = `/mnt/mmc_ovip_rw` (ext4 rw). What guest code must
  reproduce is therefore a **partition-index** requirement, never a
  sector-geometry one — the emulated persist medium can be any size, as
  long as it reaches the guest under the device name the udev shim maps
  to `/dev/persist`.

## 5. `usbotg` gadget findings

**Verified 2026-12-12** (`dtc -I dtb -O dts` both files): the `usbotg` node
(`usb@02184000`) is **byte-identical** between `board-orig.dtb` and
`board-rt.dtb` — `status = "okay"` in both, with `compatible =
"fsl,imx6q-usb", "fsl,imx27-usb"`, `reg = <0x2184000 0x200>`,
`interrupts = <0x00 0x2b 0x04>`, `fsl,usbphy = <0x1a>`,
`fsl,usbmisc = <0x1b 0x00>`, `fsl,anatop = <0x0c>`, `vbus-supply = <0x1c>`,
`disable-over-current`, `otg-ignore-pin-id`. The `ci_hdrc` USB gadget path
in the emulator DTB is unchanged from the stock lane (gadget mode off; the
USB-over-QEMU test device lane from P1 does not use it). No changes proposed.

## 6. Open items (Wave 60)

Resolved 2026-12-12 (facts above):

1. ~~Dump `dtc -I dtb -O dts emulator/images/board-rt.dtb`…~~ — done;
   §4/§5 now carry the verbatim `usdhc3` diff (`okay`/0x08 →
   `disabled`/0x04) and the byte-identical `usbotg` node.
2. ~~Confirm `/dev/persist` creation site~~ — done:
   `/usr/lib/udev/rules.d/10-data-mount.rules`, variant-selected (§3).
3. ~~Decide whether `mmcblk1p4` geometry needs replicating~~ — done: not
   needed and not statically present (§4a).

Still open:

4. Wire the `snapshot=on` storage drive into `run-real.sh` behind the
   existing lane flags (`NAC_RT_EXTRA_SD` already carries a read-only
   medium; a writable persist medium needs its own knob); keep the shipped
   mount unit untouched.
5. Exact RTP constants: the `SOF` byte value, `FC` bit semantics,
   `RTP_SYNC_FRAME_OVIP`, `RTP_ADMIN_LEN`, and whether the length field is
   8- or 16-bit. The Ghidra provider was unavailable this session (REA
   needs ≥ 12.2; installed 12.1.4); re-run the parser-field disassembly
   (the function that references the `rtppars:sof value` strings — not
   `rtp_start_parser` itself) when a provider is back. Until then
   `tools/stock_persist_vuc.py` treats these as caller-supplied, never
   guessed.
6. `tools/native-lcdif.dtsi` header claims a full board DTB decompilation
   exists somewhere; locate/commit it or drop the stale reference.
7. Content of the shipped `Data-mnt\x2dwt.mount.requires/` directory
   (literal-backslash dirname, sits next to the plain-named units) — not
   inspected this session.
8. Emulator-side: which transport the persist medium ultimately uses
   (`usb-storage` + udev shim vs a DTB rebuild enabling `usdhc3`) — decide
   when the guest-overlay work starts; `tools/stock_persist_vuc.py`
   supports both.
