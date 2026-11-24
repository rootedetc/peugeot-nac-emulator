# ASSETS — files intentionally not in git

This repository contains **source, notes, tools, evidence (PNG/log), payload
research and decompilation**. It does **not** contain the Peugeot firmware,
firmware images, third-party clones, local toolchains or raw PPM evidence:
those are large and/or proprietary. This file lists exactly what must be
provided out-of-band, where it goes, and how to verify it.

> Do **not** commit firmware, the SWL tar, `rootfs-sd.img`, third-party clones,
> or anything under `firmware/` to a public repo. This project is private and
> for the owner's own vehicle/research.

Run the checker:

```sh
python3 tools/check_assets.py          # required assets + debs
python3 tools/check_assets.py --repos  # also the optional third-party clones
```

## 1. Required firmware (target `44.07.33.32_NAC-r0`, NAC Wave 4)

**Public source (owner-confirmed):**
[NAC & RCC Updates — NAC Wave 4](https://sites.google.com/view/nac-rcc/system/nac/wave-4).
The exact update is the official 6,312,212,480-byte tar linked there:
`https://ds4emloty3shq.cloudfront.net/CONTINENTAL/NAC_EU/ovip-int-firmware-version/PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar`
(SHA-256 `5bb9de22b431c0cc1f2a74020ae3251d47ec30cc394baa2ff8cb19877c6e3d3c`).
The owner confirms this public firmware download is fine for this private
project.

> **Important:** the public tar is the official **update package**. The emulator
> runs the owner's already **decrypted/unpacked** trees
> (`extract/SWL/…/Firmware/AUTO` and `unpacked/rootfs-nand/ubifs-root`), or the
> minimal boot bundle below. The repo does not include decryption/DRM-bypass
> tooling; ask the owner for the decrypted tree or the minimal bundle rather
> than trying to unpack the official update yourself.

All paths are relative to the repo root. The reviewed local sizes are shown;
`tools/check_assets.py` enforces minimum sizes only, so a different exact
firmware revision may need the pins in `notes/FINDINGS.md` re-checked.

| Path | ~Size | Why |
|---|---:|---|
| `firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img` | 1.0 GiB | the boot SD rootfs (QEMU `snapshot=on`) |
| `firmware/w4-44.07.33.32/emulator/images/zImage` | 2.5 MiB | kernel |
| `firmware/w4-44.07.33.32/emulator/images/board-rt.dtb` | 56 KiB | diagnostic-lane device tree |
| `firmware/w4-44.07.33.32/emulator/images/board-headless.dtb` | 56 KiB | stock-lane device tree |
| `firmware/w4-44.07.33.32/emulator/images/earlyaudio-dynamic-emmc.cpio` | 4.9 MiB | stock initramfs (used by the stock lane; `rt.cpio.gz` is derived) |
| `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/` | 620 MiB on disk (≈1.1 GiB file-size sum) | unpacked rootfs: firmware libs, Qt, QML, assets |
| `firmware/w4-44.07.33.32/extract/SWL/001315031692686757/Firmware/AUTO/1010110/NAC_B2/OVIP/readwrite-data.tar.gz` | 606 KiB | RW data (welcome/ambiance) |
| `.../Firmware/AUTO/Universes/ui-app-data-resource.tar.gz` | 6.9 MiB | UI app data |
| `.../Firmware/AUTO/Universes/ui-gm-wvga.tar.gz` | 72 MiB | GM welcome image (factory asset) |
| `.../Firmware/AUTO/Universes/ui-pixel-wvga.tar.gz` | 329 MiB | Pixel ambiance/tile assets |
| `.../Firmware/AUTO/Universes/ui-pixel-hd.tar.gz` | 395 MiB | Pixel_hd WHD status-bar/sidebar art |

The full SWL container
`firmware/w4-44.07.33.32/PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar`
(5.9 GiB) is only needed to re-extract the `extract/` and `unpacked/` trees; it
is not read at boot if those trees are present.

Optional but useful for RE: `firmware/w4-44.07.33.32/unpacked/ui/` (39 MiB,
extracted QML/UI) and `firmware/w4-44.07.33.32/unpacked/rwdata/` (18 MiB).

### How to provide it

- Copy the `firmware/` tree next to this repo's `tools/` (same relative layout)
  using a private transfer (external disk, private object store, or the remote
  runner's persistent volume). Do not add it to git.
- For a remote Codex environment, mount/upload it at the same path; the prompt
  in `CODEX-REMOTE-PROMPT.md` tells the agent to run `check_assets.py` first.

### Is the public firmware download the only missing piece?

* **To boot with the minimal bundle:** yes — the ~259 MB bundle (or the owner's
  decrypted/unpacked trees) is the only external input. No mount, no 13 GB tree.
* **To build from the public tar alone:** no. The official tar is the **update
  package**; a from-scratch build also needs the decrypted `extract/SWL/…` tree,
  the unpacked UBIFS rootfs (`unpacked/rootfs-nand/ubifs-root`), and the image
  preparation (`tools/qemu_prep.py` + `repos/psa_NAC-emulator/tools/dtb.py` +
  the `dissect` Python package), plus Zig/QEMU and the guest libs/busybox.
  The repo does not include decryption/DRM-bypass tooling; ask the owner for
  the decrypted tree or the bundle.
* **For full remote work:** also the host toolchain and a headless viewer
  (`tools/headless_witness.py`, task T0); boot-dependent tasks need the bundle
  or an owner-run loop.

## 2. Debian packages (these ARE in git)

`emulator-rt/debs/*.deb` — 58 pinned Debian jessie packages for Mesa softpipe
and Xvfb, plus the vendored `render-packages.json` (upstream:
`repos/psa_NAC-emulator/tools/render-packages.json`). `prepare_rt.py` extracts
them into `emulator-rt/guest/mesa/` at build time.

## 3. Toolchain (not in git)

- **Zig 0.14.1** at `tools/zig/zig` (download from ziglang.org; the build uses
  target `arm-linux.3.10.0-gnueabihf.2.18`, `-mcpu=cortex_a9`, `-nostdlib`,
  `ld.lld -shared --allow-shlib-undefined`). Never add `-z now`.
- **QEMU** (`qemu-system-arm`); macOS `brew install qemu`, Linux
  `apt install qemu-system-arm`. Set `NAC_QEMU=/path/to/qemu-system-arm` if it
  is not on `PATH`.
- **Python 3.9+** (stdlib only for the core tests); `Pillow` only for PNG
  saving in some witnesses.
- **macOS only:** Xcode command-line tools (`swiftc` for the AppKit viewer).
  Linux/remote uses a headless runner (see `CODEX-REMOTE-PROMPT.md`).

## 4. Remote environment without the firmware (no mount needed)

A remote runner can work in two modes:

**Mode A — repo-only (default).** The agent does host-side engineering with
synthetic NACF frames and the host self-tests; boot-dependent tasks are prepared
as exact commands for the owner to run locally. This needs **no firmware**.
The headless runner, viewer, performance work, static analysis, docs and patch
plans all live here.

**Mode B — minimal boot bundle.** If you want the remote agent to run the real
emulator, build a ~300 MB bundle on the Mac and upload it once as a **private
GitHub release asset**; the agent downloads it with `gh` — no mount/volume:

```sh
./tools/make_boot_bundle.sh              # -> dist/nac-boot-bundle.tar.zst (~300 MB)
# owner decision: proprietary firmware, private repo only
gh release create boot-assets dist/nac-boot-bundle.tar.zst \
  -R rootedetc/peugeot-nac-emulator --title "Minimal boot assets (private)" \
  --notes "Owner-provided firmware subset; private only."
```

Remote side (authenticated `gh`):

```sh
./tools/fetch_boot_bundle.sh             # downloads/unpacks at the repo root
NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py
python3 tools/check_assets.py --staged
```

The bundle contains only: `rootfs-sd.img`, `zImage`, `board-rt.dtb`,
`board-headless.dtb`, the stock initramfs, the small `readwrite-data`/app-data
tars, the pre-extracted Pixel/Pixel_hd assets, `busybox`, `libc`, `libdl` and
`libdbus`. It deliberately excludes the 13 GB source tree and the 800 MB
universe tars. `NAC_RT_ASSETS_STAGED=1` tells `prepare_rt.py` to use the
pre-extracted assets instead of the universe tars.

> Uploading Peugeot firmware to a private GitHub release is the owner's call
> (proprietary bytes; private repo only, never public). If that is not
> acceptable, use Mode A and run the boots on the Mac.

## 5. Third-party clones (not in git)

See `REPOS.md` for URLs/pins. The boot/build does **not** need most of them:

- `repos/psa_NAC-emulator/tools/render-packages.json` is vendored, so the deb
  build works without the clone.
- The AA candidate is already staged in `emulator-rt/build/aa-candidate/r3`
  (hash-pinned), so the payload lane builds without the Steprant clone.
- `repos/psa-nac-usbserial-overflow` is needed only for the hardware exploit
  (`nac_pwn.py`, `lab/gen_blob.py`).
