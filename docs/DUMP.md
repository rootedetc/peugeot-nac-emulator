# Firmware dump and asset setup

The emulator needs software from a NAC Wave 4 head unit you own. The repository does not include that software. Keep your dump private: it can contain personal data and proprietary files. Do not commit or share it.

## What you need

- Your own NAC Wave 4 unit, with a reliable power supply for the duration of the dump.
- A USB stick with at least 8 GB free; use 16 GB or more for the documented dump procedure. Maps need substantially more space.
- Root SSH access to the unit and a computer on the same network. Setting up SSH is outside this guide; see the community project [open-my-nac](https://github.com/ludwig-v/open-my-nac).
- Enough free space on your computer for the dump and prepared emulator assets.

## Make and check a dump

Follow [DrumSlayers' dump guide](https://github.com/DrumSlayers/psa-nac-emulator/blob/main/docs/DUMP.md) for its USB procedure. Its dump script belongs to that project, not this repository. Read its instructions and limitations before running it. The procedure reads the NAC's storage; it writes the dump to the USB stick and temporarily remounts that stick writable. Do not write to the head unit's storage. Keep the unit powered until the procedure finishes, and never run an engine in an enclosed space.

The reference procedure collects the system filesystem (`system.tar`), eMMC data partitions including application data, and flash/MTD contents and metadata. Device names can differ between units: check `/proc/partitions` and `/proc/mtd` as described in the reference instead of assuming a particular device. Preserve the original files and their names.

On your computer, verify the stick before copying it, then verify the copy too. From inside each dump directory, using the checksum file supplied by the dump procedure:

```sh
md5sum -c MD5SUMS
```

All entries should report `OK`. If you create a SHA-256 manifest instead, verify it with `sha256sum -c SHA256SUMS`. Use tools available for your operating system; checksum utilities may need installing on macOS. A checksum confirms a copy matches its manifest, not that the source was complete or consistent.

## Prepare the local assets

A raw dump is **not** the prepared image this emulator expects. In particular, DrumSlayers' split partition files cannot simply be renamed to `rootfs-sd.img`. The repository does not currently provide a documented end-to-end conversion from that dump into this project's boot image and staged assets. You need a compatible, privately prepared asset set; use the layout below to check it. The paths are relative to the asset root, which can be this checkout or a separate directory.

```text
firmware/w4-44.07.33.32/
  emulator/images/
    rootfs-sd.img
    zImage
    board-rt.dtb
    board-headless.dtb
    earlyaudio-dynamic-emmc.cpio
  unpacked/rootfs-nand/ubifs-root/       # extracted guest root filesystem
  extract/SWL/001315031692686757/Firmware/AUTO/
    1010110/NAC_B2/OVIP/readwrite-data.tar.gz
    Universes/ui-app-data-resource.tar.gz
    Universes/ui-gm-wvga.tar.gz
    Universes/ui-pixel-wvga.tar.gz
    Universes/ui-pixel-hd.tar.gz
emulator-rt/images/rt-stock-full.cpio.gz # stock runtime initramfs
emulator-rt/guest/assets/
  readwrite-data.tar.gz
  ui-app-data-resource.tar.gz
  factory-welcome.png
  factory-peugeot-welcome.png
  pixel-ambiance/FOND_Utilitaires.png
  pixel-whd/FOND_trame_whd.png
tools/zig/zig                           # Zig 0.14.1 executable
```

The full asset check expects the extracted root filesystem and the archives under `AUTO`. The staged bundle check also expects the listed files under `emulator-rt/guest/assets` and guest libraries within `ubifs-root`. These are preparation outputs, not necessarily files with those names on the unit. This layout targets firmware 44.07.33.32; another revision may need additional work. See `tools/check_assets.py` for the precise checks.

In the launcher, select the **asset root** containing `firmware/`, `emulator-rt/`, and `tools/`, not the `w4-44.07.33.32` directory itself. For the command-line launcher, set `NAC_ASSETS` to that same root when it is outside the checkout. The boot image is opened with QEMU's snapshot mode so guest writes do not alter it.

Optional media can stay elsewhere: pass `--usb-mp3 ./music` for a local MP3 file or directory, and `--nav-map ./owner-map.img` for your own read-only navigation map image. TomTom map tiles require the owner's `PSA.NKS`; having an image alone does not ensure the tiles will work. Do not share that file.

## Verify your setup

From the repository root, with `NAC_ASSETS` set if the assets are elsewhere, run:

```sh
python3 tools/check_assets.py --doctor
sh tools/check_host.sh
```

Read the reported missing assets and host dependencies and resolve them before launching. Run `python3 tools/check_assets.py` for the full asset list or `python3 tools/check_assets.py --staged` for the staged bundle check. These checks do not prove that the dump or every emulator feature will work.
