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

### Owner map-SD dump (OD1 — owner confirmed 2026-12-06, path pending)

The complete installed `/media/nav/map` tree from the owner's matching W4 unit
(NDS map dataset; the official update tar ships only the 16 KB `PSA.NKS`
placeholder). When the owner supplies the export:

- keep it **outside the repo tree** at `~/nac-owner-nav/` (parent of `map/`),
  with a per-file `owner-nav.sha256` manifest in the parent — never commit it
  or any image built from it (vehicle-proprietary cartography; same rule as
  `firmware/`);
- record path + manifest sha256 + provenance here and in the run evidence
  JSON (STATUS §7.6 OD1-plan step a);
- the QEMU lane attaches it read-only via a disposable ext4 image
  (`~/nac-owner-map-w4.ext4`, `-drive …,readonly=on` + `usb-storage`, rootfs
  stays `snapshot=on`) and stages it into the guest with
  `emulator-rt/guest/nac-owner-map.sh` before the nav stack starts.
- For a remote Codex environment, mount/upload it at the same path; the prompt
  in `CODEX-REMOTE-PROMPT.md` tells the agent to run `check_assets.py` first.

### OD1 canonical source DELIVERED 2026-12-06 (W16) — PSA map update tar (EXTERNAL asset, never committed)

The owner supplied the official **map update tar** instead of a raw SD dump
(CEO directive 2026-12-06, OD1 resolved):

| Field | Value |
|---|---|
| Path | `/Users/marko/Downloads/PSA_map-eur_21.0.0-r0-NAC_EUR_WAVE4.tar` |
| Size | 19,021,742,080 bytes |
| SHA-256 | `27e14a904c13a1fa698007629150e70d53e84f401af3fb5ef81b8fc5fb8e6580` |
| Format | PSA SWL update package: `UpdateInfo.xml` (UpdateType `map-eur`, `21.0.0-r0`, provider TOMTOM, EcuType `NAC_EUR_WAVE4`, UpdateID `002315011786985407`), signed `MediaVersion.ini`, `HashList.ini` per-file sha256, one `map-eur_21.0.0-r0_armv7a.ipk` meta package + 10 `.ttpkg` TomTom CS-V1.0 map containers under `SWL/002315011786985407/Data/data-pkg/NAV/MAP/` |
| Provenance | Official Peugeot/Continental cartography download for NAC EUR WAVE4 (owner-authorized); licensed content — **never commit the tar, any extracted file, or any image built from it** |

W16 handling (see `notes/nav-mapsd-wiring-2026-12-06.md`):

- the tar stays at its Downloads path (read-only); the unpacked plain payload
  and all derived images live outside the repo at
  `/Users/marko/nac-external-assets/nav-map-eur-21.0.0-r0/`
  (`sd-root/map/` unpacked tree, full per-file manifest `manifest-full.sha256`
  sha256 `8f0944f8cb8f349c3d92f13f86b49aec8704f2c94a9b95cd0dd253d9c32b0f34`,
  ext4 base `nav-map-sd.img` label `NAC_OWNER_NAV` sha256
  `c32b07d0c11967dd7b3388dedd0f61a33517d77a8efacfa8dbfe20092b6264b9`,
  qcow2 overlay `nav-map-sd-overlay.qcow2` backed by that base);
- QEMU attaches only the **overlay** (`snapshot=on`; backing file opened
  read-only — the instant-boot rule), base sha256 recorded before/after every
  run in the run evidence (`sd-base-sha256-{before,after}.txt`);
- the guest mounts it read-only (`mount -t ext4 -o ro,noload` at
  `/mnt/owner-nav`) and stages `map/` to `/media/nav/map` before the nav stack
  starts (`NAC_RT_OWNER_MAP=1` hook in `tools/six_tile_witness.py`, branch
  `zeron/orch-nav-mapsd`); nothing under `evidence/` but logs/PNG/JSON.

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
./run-real.sh --skip-build               # macOS; Linux needs T0 headless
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
