# ASSETS — files intentionally not in git

This repository contains **source, notes, tools, evidence (PNG/log), guest script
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

### Owner NDS map dataset (OD1 — canonical source confirmed 2026-12-06, CEO)

**Canonical source (size + sha256 verified on the owner Mac 2026-12-06):**
`/Users/marko/Downloads/PSA_map-eur_21.0.0-r0-NAC_EUR_WAVE4.tar` —
19,021,742,080 bytes, SHA-256
`27e14a904c13a1fa698007629150e70d53e84f401af3fb5ef81b8fc5fb8e6580`.
It is an SWL update container (`SWL/002315011786985407/`, 29 tar entries); the
actual NDS map payload is `SWL/002315011786985407/Data/data-pkg/NAV/MAP/`:
10 `.ttpkg` packages (2× `CG-TT-PSA.P6CNS.U-MAP.EUR.NDS-21.0.0_{0,1}`, 8×
`CG-TT-PSA.P6CNS.U-mMAPPUR.PIN.NAV.EUR.MIX.NDS-21.0.1_{0..7}`) plus
`UpdateInfo.xml` at the tar root (`UpdateType=map-eur`,
`UpdateVersion=21.0.0-r0`, `UpdateProvider=TOMTOM`,
`EcuType=NAC_EUR_WAVE4`, `UpdateID=002315011786985407`,
`UpdateSize=19021695466`). The firmware tar ships only the 16 KB `PSA.NKS`
placeholder; this map tar is the real dataset. W16 format verdict (STATUS
§7.8): each `.ttpkg` = 131-byte `CS-V1.0` `_unprot_` header (`version=CS-V1.0`,
32-byte hash, `package=<uuid>_1_arm`) + an embedded ustar archive starting at
offset 131 + zero padding to the package size; the unpacked payload is
4,782,010,368 bytes of `ZV-zlib` ZipVFS NDS databases under
`<uuid>_1_arm_data/DATA/00000028/…` (`PRODUCT.NDS`, `PRODUCT.NUC`,
`UR_*/BB_*.NDS`, `DTM.NDS`, `O3D.NDS`, `00000001.NUS`) — **no file literally
named `ROOT.NDS`** (the engine's open anchor per W10 RE is
`/media/nav/map/ROOT.NDS`; staged as a hardlink of the product DB, labelled
hypothesis).

W16 staging — all **outside the repo tree**, never committed (vehicle-
proprietary cartography, same rule as `firmware/`; the source tar is opened
read-only and never written):

- extraction (ONLY the NAV/MAP payload + `UpdateInfo.xml`):
  `~/nac-owner-map-w4/extract/` with per-file manifest
  `~/nac-owner-map-w4/extract.sha256` (10 `.ttpkg` + `UpdateInfo.xml`);
- unpacked/staged tree `~/nac-owner-map-w4/share/` (`share/map/DATA/…`,
  `map/ROOT.NDS` hardlink, `map/current` → MIX product dir, `UpdateInfo.xml`)
  with the full manifest `share/owner-nav.sha256` (host-verified
  `sha256sum -c`) and the in-guest sentinel `share/owner-map-sentinel.sha256`
  (6 small entries; full manifest would take too long to hash under TCG);
- disposable read-only transport image
  `~/nac-owner-map-w4/nac-owner-map-w4.ext4` (5,528,092,672 bytes, SHA-256
  `0de6edd2c3ed95b17b5d8c15d0d75d834abf70690b17fbfc8c8b9ef9a88460ca`,
  built `mke2fs -t ext4 -O ^64bit,^metadata_csum,^orphan_file -L NAC_OWNER_NAV
  -d share …`), attached via `~/nac-owner-map-w4/qemu-owner-map.sh` (`NAC_QEMU`
  override) as `-drive …,format=raw,readonly=on -device
  usb-storage,drive=…,bus=usb-bus.0` — rootfs stays `snapshot=on`;
- provenance + per-file hashes in the evidence JSON
  `evidence/nav-map-w4-2026-12-06/extraction-manifest.json` (STATUS §7.6
  OD1-plan step a; §7.8 verdict).

The QEMU lane (W3 run2, executed by W16 in `zeron/orch-nav-fdt`, gate-only via
`tools/qemu_gate.sh`) mounts the image read-only at `/mnt/owner-nav` and
stages it into `/media/nav/map` with the baked
`emulator-rt/guest/nac-owner-map.sh` before the nav stack starts (host-side
opt-in `NAC_RT_OWNER_MAP=1` in `tools/six_tile_witness.py`, commit `796fdf1`;
no rebuild). The SWL installer/update path is **never** run on the guest
(SWL writes forbidden) — the nav lane stages DATA only. For a remote Codex
environment, place the tar at the same path; `tools/check_assets.py` runs
first per `CODEX-REMOTE-PROMPT.md`.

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

### Linux x86_64 build and boot

The Ubuntu 24.04 reference uses `cc`, `make`, Ninja, `pkg-config`, Python 3
with `venv`, GLib, Pixman, zlib, `dtc`, `cpio`, `zstd`, and `debugfs`.
Install the libslirp development package before building if the same QEMU
will run the combined lane (`-netdev help` should list `user`). For example:

```sh
sudo apt install build-essential git ninja-build pkg-config python3-venv \
  libglib2.0-dev libpixman-1-dev zlib1g-dev libslirp-dev \
  device-tree-compiler cpio zstd e2fsprogs
```

Stage the hash-checked [boot bundle and Linux Zig 0.14.1](RELEASE-ASSETS.md),
then run `python3 tools/check_assets.py --staged` and
`python3 tools/check_rootfs_image.py`. The minimal bundle can use the prebuilt
diagnostic initrd. A source rebuild also needs the guest pthread and
persistence libraries. If missing, copy their real contents from the pinned
SD image with read-only `debugfs`; dump the referents, not the symlinks:

```sh
fw=firmware/w4-44.07.33.32
image="$fw/emulator/images/rootfs-sd.img"
tree="$fw/unpacked/rootfs-nand/ubifs-root"
test -s "$tree/lib/libpthread.so.0" || \
  debugfs -R "dump /lib/libpthread-2.18.so $tree/lib/libpthread.so.0" "$image"
test -s "$tree/usr/lib/libpersistence_client_library.so.7" || \
  debugfs -R "dump /usr/lib/libpersistence_client_library.so.7.3.10 $tree/usr/lib/libpersistence_client_library.so.7" "$image"
NAC_RT_MINIMAL=1 NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py
```

Build QEMU and the full stock initrd, then run the selected lane through the gate:

```sh
sh tools/build_qemu_native.sh
PYTHONPATH=tools python3 -c 'from stock_full_boot import build_image; build_image(with_display=True)'
sh tools/qemu_gate.sh ./run-native-qemu.sh --stock-ui --headless
```

If the patched native QEMU binary is installed elsewhere, set
`NAC_NATIVE_QEMU` to its absolute path for the native launcher.
For `NAC_STOCK_HOME_PLUGIN=1` on Linux, also set
`NAC_QEMU_PLUGIN_HEADER` to the QEMU source tree's
`include/plugins/qemu-plugin.h`. The observer checks an exact QEMU binary
hash and guest artifact hashes and refuses an unrecognized build; a
successful QEMU build alone does not establish observer compatibility.

For the headless combined witness, use the same QEMU binary if built with
libslirp:

```sh
NAC_QEMU="$HOME/nac-qemu-native/qemu-system-arm" NAC_RT_STREAM_PARK=0 \
  sh tools/qemu_gate.sh env SIX_TILES=media \
  SIX_EVIDENCE=evidence/my-linux-media python3 -u tools/six_tile_witness.py
```

The boot bundle is not the full host-side fixture tree. Some contract tests
also read unpacked firmware files or the shipped UI data archive. Firmware,
initrds, and owner map data remain local.

## 4. Remote environment without the firmware (no mount needed)

A remote runner can work in two modes:

**Mode A — repo-only (default).** The agent does host-side engineering with
synthetic NACF frames and the host self-tests; boot-dependent tasks are prepared
as exact commands for the owner to run locally. This needs **no firmware**.
The headless runner, viewer, performance work, static analysis, docs and patch
plans all live here.

**Mode B — the `boot-assets` release (already published).** The private
release <https://github.com/rootedetc/peugeot-nac-emulator/releases/tag/boot-assets>
provides the minimal boot subset and the Linux Zig toolchain; no mount/volume is
needed. Remote (authenticated `gh`):

```sh
gh release download boot-assets -R rootedetc/peugeot-nac-emulator
./tools/fetch_boot_bundle.sh             # bundle + SHA-256 verify + unpack
./tools/fetch_prebuilt_initrd.sh         # optional: prebuilt rt*.cpio.gz
./tools/setup_remote.sh                  # Python deps + Zig from the release
NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py
python3 tools/check_assets.py --staged
sh tools/qemu_gate.sh ./run-real.sh       # macOS; use the headless witness on Linux
```

Assets and hashes are in `RELEASE-ASSETS.md`: `nac-boot-bundle.tar.zst`
(259 MB), `zig-x86_64-linux-0.14.1.tar.xz`, `zig-aarch64-linux-0.14.1.tar.xz`.
QEMU is **not** in the release: use an environment with `qemu-system-arm`, try
`tools/install_qemu_local.sh` (no-sudo `.deb` extraction), or set `NAC_QEMU`. If
none works, use Mode A and run boots on the Mac.

## 5. Third-party repos (vendored in git)

`repos/` now contains the public repos as plain working trees (no nested
`.git`), so a fresh checkout has them. `repos/VENDORED.md` records the upstream
URL/commit/license; `REPOS.md` explains each. The only deliberately omitted
large directory is `repos/arduino-psa-nac_rcc_cirocco/Calibrations/` (278 MiB of
car calibration blobs; clone upstream if needed). Toolchains (Zig/Ghidra/JDK)
are not vendored; `tools/setup_remote.sh` downloads Zig.
