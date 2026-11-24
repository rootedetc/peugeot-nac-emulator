# FIRMWARE — public source and what the emulator needs

The firmware itself is **not in git** (6.3 GB + proprietary update packaging).
This file records the public source and the exact layout the emulator expects.

## 1. Public download

**NAC & RCC Updates — NAC Wave 4:**
<https://sites.google.com/view/nac-rcc/system/nac/wave-4>

Exact update (official 6,312,212,480-byte tar linked from that page):

```
https://ds4emloty3shq.cloudfront.net/CONTINENTAL/NAC_EU/ovip-int-firmware-version/
PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar
```

- SHA-256: `5bb9de22b431c0cc1f2a74020ae3251d47ec30cc394baa2ff8cb19877c6e3d3c`
- Update ID: `001315031692686757`

Download with:

```sh
tools/fetch_firmware.sh          # curl -C - into firmware/w4-44.07.33.32/
```

The owner confirms this public firmware download is fine for this private
project. The tar is the **official update package**; the emulator does not read
it directly.

## 2. What the emulator actually reads

```
firmware/w4-44.07.33.32/
├── emulator/images/
│   ├── rootfs-sd.img              # 1 GiB power-of-two SD rootfs
│   ├── zImage                     # kernel
│   ├── board-rt.dtb               # diagnostic lane
│   ├── board-headless.dtb         # stock lane
│   └── earlyaudio-dynamic-emmc.cpio
├── extract/SWL/001315031692686757/Firmware/AUTO/
│   ├── 1010110/NAC_B2/OVIP/readwrite-data.tar.gz
│   └── Universes/ui-app-data-resource.tar.gz
│       (the full build also reads ui-gm-wvga / ui-pixel-wvga / ui-pixel-hd
│        unless NAC_RT_ASSETS_STAGED=1 uses the pre-extracted assets)
└── unpacked/rootfs-nand/ubifs-root/
    ├── bin/busybox
    ├── lib/libc-2.18.so, libc.so.6, libdl-2.18.so, libdl.so.2
    └── usr/lib/libdbus-1.so.3
```

`firmware/.../unpacked/ui/` (QML/UI) and `unpacked/rwdata/` are useful for RE
but not required to boot.

## 3. How the images are made

`tools/qemu_prep.py` builds `emulator/images/*` from the **decrypted** SWL tree
(`extract/SWL/.../Firmware/AUTO`). It needs:

- `repos/psa_NAC-emulator/tools/dtb.py` (vendored),
- Python `dissect.util` (`requirements.txt`),
- the decrypted `AUTO/` files (kernel `.nbx`, `rootfs-emmc.fsn`, bootloader,
  earlyaudio).

The rootfs tree is unpacked with `repos/ubi_reader` (UBIFS).

> The public tar is an update package. The owner's `extract/`/`unpacked/` trees
> are the decrypted/unpacked results. The repo does not contain a
> decryption/DRM-bypass script or keys; if the official tar is still in update
> packaging, use the owner-provided decrypted tree (or the minimal boot bundle
> in `ASSETS.md`). Do not attempt to bypass the packaging yourself.

## 4. Shortcuts

- **Owner's minimal boot bundle:** `tools/fetch_boot_bundle.sh` downloads a
  ~259 MB private release asset and unpacks the minimal subset; then
  `NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py`. No 6.3 GB tar needed.
- **Full tree already present:** run `python3 tools/check_assets.py`, then
  `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`.
