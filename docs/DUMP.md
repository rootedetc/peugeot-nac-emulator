# Getting Firmware & Assets

This repo does not include firmware, keys, or proprietary assets. Keep your local files out of Git.

## Where the firmware comes from

### Option 1: Official PSA Wave 4 update package

The emulator targets **NAC Wave 4 `44.07.33.32`** (update ID `001315031692686757`).

- Community index: [NAC & RCC Updates — Wave 4](https://sites.google.com/view/nac-rcc/system/nac/wave-4)
- Expected SHA-256 of `PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar` (~6.3 GB):
  ```
  5bb9de22b431c0cc1f2a74020ae3251d47ec30cc394baa2ff8cb19877c6e3d3c
  ```
- You can fetch it into `firmware/w4-44.07.33.32/` with `sh tools/fetch_firmware.sh`.

> The official `.tar` is packaged for head-unit updates and cannot be booted directly. This repo does **not** include decryption keys or bypass tools — you need the extracted/decrypted `AUTO/` tree and unpacked rootfs.
>
> For working with official updates, [ludwig-v/psa-nac-firmware-reverse-engineering](https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering) provides:
> - **Official CDN links** for Wave 1–4 updates (including `44-07-33-32`)
> - `Scripts/decrypt_SWL.sh` — batch-decrypts an extracted `SWL/` folder using your `.key` file
> - `Scripts/decrypt_smime_file.sh` — decrypts a single S/MIME-wrapped firmware archive
> - `Scripts/mount_ubifs_nac.sh` — mounts a decrypted `rootfs.fsn` UBIFS image
> - *(No `.key` files are included there either — you must supply your own.)*

### Option 2: Dump your own head unit (read-only)

If you own a NAC Wave 4 unit with root SSH access (see [open-my-nac](https://github.com/ludwig-v/open-my-nac)), you can read the partitions onto a 16 GB+ USB stick using [DrumSlayers' dump guide](https://github.com/DrumSlayers/psa-nac-emulator/blob/main/docs/DUMP.md) and verify with `md5sum -c MD5SUMS`.

---

## Expected local folder layout

Point the launcher (or `NAC_ASSETS`) at the **root folder** containing `firmware/`, `emulator-rt/`, and `tools/`:

```text
firmware/w4-44.07.33.32/
  emulator/images/
    rootfs-sd.img                          # 1 GiB SD rootfs image (mounted snapshot=on)
    zImage                                 # kernel
    board-rt.dtb
    board-headless.dtb
    earlyaudio-dynamic-emmc.cpio
  extract/SWL/001315031692686757/Firmware/AUTO/
    1010110/NAC_B2/OVIP/readwrite-data.tar.gz
    Universes/ui-app-data-resource.tar.gz
    Universes/ui-gm-wvga.tar.gz
    Universes/ui-pixel-wvga.tar.gz
    Universes/ui-pixel-hd.tar.gz
  unpacked/rootfs-nand/ubifs-root/         # extracted rootfs

emulator-rt/
  images/rt-stock-full.cpio.gz
  guest/assets/                            # staged UI archives & PNGs

tools/zig/zig                              # Zig 0.14.1 (for building guest shims)
```

Optional:
- `--usb-mp3 ./music` — any local folder of MP3 files.
- `--nav-map ./owner-map.img` — your own read-only TomTom map image (requires your unit's `PSA.NKS`).

---

## Check your setup

```sh
python3 tools/check_assets.py --doctor
```

Use `python3 tools/check_assets.py` for the full file checklist.
