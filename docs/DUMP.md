# PSA NAC Emulator — complete setup guide

This is the single start-to-finish guide for getting the emulator running on
macOS (Apple Silicon) or Linux. It covers the full path from the official
public firmware update to a launch-ready asset root.

**Target:** NAC Wave 4 `44.07.33.32_NAC-r0`, update ID `001315031692686757`.

**Safety:** this project never writes to NAND, eMMC, or SWL devices. QEMU runs
with `snapshot=on` (the guest sees a disposable overlay). No physical car is
required. Firmware, keys, and proprietary files are never committed to git —
everything downloaded or decrypted stays in gitignored local directories.

---

## Overview: two ways to get assets

| Path | What you need | Time | Guide section |
| --- | --- | --- | --- |
| **Online pipeline** (recommended) | Internet connection, ~8 GB free disk | 30–60 min | [Section A](#a-online-pipeline-from-the-official-update) |
| **Existing extracted tree** | An already extracted + decrypted Wave 4 tree | 5–15 min | [Section B](#b-prepare-from-an-existing-extracted-tree) |

Both paths converge on the same asset root layout and the same Launch step.

---

## Prerequisites

| Tool | macOS | Linux | Used for |
| --- | --- | --- | --- |
| `python3` (≥ 3.10) | preinstalled / `brew install python` | `apt install python3` | pipeline tool, UBIFS unpack |
| `openssl` | preinstalled (LibreSSL) or `brew install openssl` | `apt install openssl` | S/MIME decryption |
| `curl` | preinstalled | `apt install curl` | firmware download |
| `ubi_reader` | `pip3 install ubi_reader` | `pip3 install ubi_reader` | UBIFS rootfs extraction (pure Python, no mount needed) |
| `cargo` (Rust) | `brew install rust` | `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \| sh` | building the launcher + prepare helper |
| ~8 GB free disk | | | tar (6.3 GB) + extracted tree + unpacked rootfs + output |

For the **online pipeline**, `ubi_reader` must be importable. Either:

```sh
pip3 install ubi_reader
# or, if pip is externally managed (PEP 668):
pip3 install --break-system-packages ubi_reader
# or clone it into the repo (gitignored, local only):
git clone https://github.com/onekey-sec/ubi_reader repos/ubi_reader
```

---

## A. Online pipeline (from the official update)

This path downloads the official public update tar, verifies it, extracts it,
decrypts the S/MIME-enveloped SWL files with the public community WAVE4 key,
unpacks the UBIFS rootfs, and prepares the emulator assets — all in one
command.

### A.1 One-command pipeline (CLI)

```sh
# From the repository root:
python3 tools/prepare_from_update.py all --output ~/PSA-NAC-Assets
```

The pipeline runs these steps in order (each is idempotent — re-running skips
completed steps):

```
fetch    Download + SHA-256 verify the official 6.3 GB update tar
extract  Extract the tar into firmware/w4-44.07.33.32/extract/
decrypt  Decrypt S/MIME SWL files + merge split parts (.fsn01, .tar.gz01, ...)
unpack   Extract the UBIFS NAND rootfs -> unpacked/rootfs-nand/ubifs-root/
prepare  Run psa-nac-prepare-assets to create boot images + stage runtime
```

### A.2 Step by step (CLI)

If you prefer to run each step individually (useful for troubleshooting or
resuming after an interruption):

```sh
# Check current progress:
python3 tools/prepare_from_update.py status

# 1. Download the official tar (resumable, SHA-256 verified):
python3 tools/prepare_from_update.py fetch

# 2. Extract the tar:
python3 tools/prepare_from_update.py extract

# 3. Decrypt SWL files. The public community WAVE4 key is fetched
#    automatically at runtime from the public ludwig-v/psa-nac-firmware-
#    reverse-engineering repository. Alternatively, supply it manually:
python3 tools/prepare_from_update.py decrypt --fetch-key
# or:
python3 tools/prepare_from_update.py decrypt --key /path/to/44.07.33-32-r0.key

# 4. Unpack the UBIFS rootfs (pure Python, no Linux mount required):
python3 tools/prepare_from_update.py unpack

# 5. Prepare the emulator assets:
python3 tools/prepare_from_update.py prepare --output ~/PSA-NAC-Assets
```

### A.3 From the launcher GUI

1. Open the launcher and go to **Set up assets** (or **Prepare…**).
2. Set **Output** to a new empty folder (default: `~/PSA-NAC-Assets`).
3. Click **Download && prepare from official update** in the "Online" section.
4. Progress appears in the log area. The 6.3 GB download, decryption, and
   UBIFS unpack can take 30–60 minutes depending on your connection.
5. When finished, the output is validated automatically. If ready, click
   **Use these assets** to select it for Launch.

### A.4 What the pipeline creates

```text
firmware/w4-44.07.33.32/                          (gitignored, local only)
├── PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar
├── .prepare-from-update/                          (step markers + fetched key)
│   ├── fetch.done
│   ├── extract.done
│   ├── decrypt.done
│   ├── unpack.done
│   ├── prepare.done
│   └── wave4.key                                  (fetched at runtime, never committed)
├── extract/SWL/001315031692686757/Firmware/AUTO/  (decrypted + merged)
│   ├── 1010101/ ... 1010184/                      (firmware components)
│   ├── 1010110/NAC_B2/OVIP/readwrite-data.tar.gz
│   └── Universes/ui-*.tar.gz
├── unpacked/rootfs-nand/ubifs-root/               (UBIFS extracted, ~620 MB)
│   ├── bin/busybox
│   ├── lib/libc.so.6 -> libc-2.18.so
│   └── usr/lib/libdbus-1.so.3 -> libdbus-1.so.3.8.13
└── emulator/images/                               (created by prepare step)
    ├── rootfs-sd.img                              (1 GiB power-of-two SD image)
    ├── zImage                                     (ARM kernel)
    ├── board-rt.dtb                               (runtime lane DTB)
    ├── board-headless.dtb                         (stock lane DTB)
    └── earlyaudio-dynamic-emmc.cpio               (early initramfs)

~/PSA-NAC-Assets/                                  (your chosen output)
├── firmware/w4-44.07.33.32/ ...                   (copied from above)
├── emulator-rt/                                   (runtime: initramfs, guest assets)
├── tools/zig/                                     (Zig toolchain, if available)
└── .nac-prepare-assets.json                       (preparation manifest)
```

### A.5 Sources used by the pipeline

All sources are public:

| What | Source |
| --- | --- |
| Update tar | Official Stellantis CDN: `https://ds4emloty3shq.cloudfront.net/CONTINENTAL/NAC_EU/ovip-int-firmware-version/PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar` (SHA-256 `5bb9de22...e3d3c`, 6,312,212,480 bytes) |
| WAVE4 decryption key | Public community repo: `https://raw.githubusercontent.com/ludwig-v/psa-nac-firmware-reverse-engineering/main/Firmware_Keys/WAVE4/44.07.33-32-r0.key` (fetched at runtime, never committed) |
| Decrypt method | `Scripts/decrypt_SWL.sh` from the same public repo (re-implemented in the pipeline tool) |
| UBIFS extraction | [onekey-sec/ubi_reader](https://github.com/onekey-sec/ubi_reader) (GPL, pure Python) |
| Boot image creation | `psa-nac-prepare-assets` (this repo, `launcher-rs/src/setup.rs`) |

---

## B. Prepare from an existing extracted tree

If you already have an extracted + decrypted Wave 4 tree (for example from a
previous run of the online pipeline, or from another authorized source):

### B.1 GUI

1. Open the launcher and go to **Set up assets**.
2. Set **Source** to the folder containing `firmware/w4-44.07.33.32/` with its
   `extract/` and `unpacked/` trees.
3. Set **Output** to a separate empty folder.
4. Click **Prepare assets**.

### B.2 CLI

```sh
# Build the helper (first time only):
cargo build --release --manifest-path launcher-rs/Cargo.toml --bin psa-nac-prepare-assets
HELPER=launcher-rs/target/release/psa-nac-prepare-assets

# Inspect the source:
"$HELPER" probe --source /path/to/source --json

# Prepare into a separate output:
"$HELPER" prepare \
  --source /path/to/source \
  --output ~/PSA-NAC-Assets \
  --runtime-source "$PWD" \
  --json

# Validate:
"$HELPER" validate --assets ~/PSA-NAC-Assets --json
```

---

## C. Launch

1. In the launcher, ensure the asset root is selected (the prepared output is
   selected automatically after a successful prepare).
2. Leave the architecture on **Native (Full Fidelity)**.
3. Click **Launch**. The first cold boot takes several minutes (~5 min on
   Apple Silicon under TCG). Subsequent boots can use `savevm`/`loadvm`
   snapshots for ~4 s resume.

---

## D. Troubleshooting

### Download issues

| Symptom | Cause | Fix |
| --- | --- | --- |
| `download failed (curl exit N)` | Network error or CDN unreachable | Re-run `fetch` — it resumes with `curl -C -` |
| `size mismatch` | Partial download | Re-run `fetch` to resume |
| `SHA-256 mismatch` | CDN file changed or corrupt download | Delete the tar and re-run `fetch` |

### Decryption issues

| Symptom | Cause | Fix |
| --- | --- | --- |
| `openssl is required` | openssl not installed | `brew install openssl` (macOS) / `apt install openssl` (Linux) |
| `could not download the public WAVE4 key` | Network error fetching key | Check connection, or supply `--key /path/to/key` |
| `key SHA-256 mismatch` | Upstream key changed | Supply the key manually with `--key` |
| `openssl failed to decrypt` | Wrong key for this firmware version | Verify you are using the WAVE4 `44.07.33-32-r0.key` |
| `non-contiguous split parts` | Missing `.fsnNN` part | Re-extract the tar (`extract --force`) |

### UBIFS unpack issues

| Symptom | Cause | Fix |
| --- | --- | --- |
| `ubi_reader is required` | ubi_reader not installed | `pip3 install ubi_reader` or clone into `repos/ubi_reader` |
| `No module named 'lzallright'` | Missing Python dependency | `pip3 install lzallright zstandard` |
| `No valid Master Node found` | Wrong LEB size or corrupt image | Verify the LEB size is 253952 (Wave 4 NAND rootfs geometry: LEB 253952, min I/O 4096) |
| `Output directory is not empty` | Leftover from previous run | Remove the output directory and re-run |
| `bin/busybox is missing` | Extraction incomplete | Re-run `unpack --force` |

### Prepare/validation issues

| Symptom | Cause | Fix |
| --- | --- | --- |
| `missing runtime initramfs` | `emulator-rt/images/rt-stock-full.cpio.gz` not staged | Provide `--runtime-source` pointing at a checkout with `emulator-rt/`, or build it with the project tools |
| `missing Pixel artwork` | `ui-pixel-hd.tar.gz` absent and no staged fallback | Ensure the decrypted `Universes/ui-pixel-hd.tar.gz` exists, or stage the pixel-whd/pixel-ambiance fallback |
| `output folder is not empty` | Output directory has content | Choose a new empty folder, or use `--force` (only works on folders marked with `.nac-prepare-assets.json`) |
| `source and output must be separate` | Output nested inside source | Choose a completely separate output directory |

### General

- **Interruption:** all steps are idempotent. Re-run the same command; completed
  steps are skipped (marked by `.done` files in `.prepare-from-update/`).
- **Starting over:** `python3 tools/prepare_from_update.py all --force` redoes
  every step. To fully reset, delete `firmware/w4-44.07.33.32/` and the output
  folder.
- **Disk space:** the full pipeline needs ~8 GB (6.3 GB tar + ~1.5 GB extracted
  + ~620 MB unpacked rootfs + ~1.5 GB output).

---

## E. Safety and legal notes

- **Public sources only.** The update tar is the official Stellantis public
  CDN download. The WAVE4 key is published in the public community
  reverse-engineering repository (ludwig-v/psa-nac-firmware-reverse-engineering).
  The pipeline does not bypass any access control beyond what the public
  community workflow documents.
- **Nothing is committed to git.** Firmware, keys, decrypted files, and
  generated images all live in gitignored directories (`firmware/`, `repos/`,
  and your chosen output path). The `.gitignore` ensures these never enter the
  repository.
- **No device writes.** The emulator runs QEMU with `snapshot=on`. No NAND,
  eMMC, or SWL device is ever written. No physical car is required.
- **No key or firmware bundling.** This repository never includes keys,
  firmware binaries, or proprietary assets. The pipeline fetches the public
  key at runtime and stores it locally with `0600` permissions.
- **Maps and USB media are optional.** Navigation maps require the owner's
  `PSA.NKS` dataset (not included). USB MP3 playback is an optional
  `--usb-mp3 ./music` flag at launch time.

---

## F. CLI reference

### `tools/prepare_from_update.py`

```text
usage: prepare_from_update.py [-h] [--base PATH] [--output PATH] [--key PATH]
                              [--fetch-key] [--key-url URL]
                              [--runtime-source PATH] [--force] [--json]
                              [--verbose]
                              {status,fetch,extract,decrypt,unpack,prepare,all}

Commands:
  status    Show which pipeline steps are complete
  fetch     Download + verify the official update tar
  extract   Extract the tar into firmware/w4-44.07.33.32/extract/
  decrypt   Decrypt S/MIME SWL files + merge split parts
  unpack    Extract the UBIFS NAND rootfs
  prepare   Run psa-nac-prepare-assets on the result
  all       Run the full pipeline (fetch -> extract -> decrypt -> unpack -> prepare)

Options:
  --base PATH          Repository/asset root (default: repo root)
  --output PATH        Output asset root for prepare (default: ~/PSA-NAC-Assets)
  --key PATH           Path to the WAVE4 private key (PEM)
  --fetch-key          Explicitly download the public community key at runtime
  --key-url URL        Override the key download URL
  --runtime-source PATH  Extra emulator-rt source for the prepare step
  --force              Redo steps even when markers exist
  --json               Emit JSON output
  --verbose, -v        Verbose logging
```

### `psa-nac-prepare-assets` (Rust helper)

```text
usage:
  psa-nac-prepare-assets probe --source PATH [--json]
  psa-nac-prepare-assets prepare --source PATH --output PATH [--runtime-source PATH] [--force] [--json]
  psa-nac-prepare-assets validate --assets PATH [--json]
  psa-nac-prepare-assets online --output PATH [--base PATH] [--force] [--json]
  psa-nac-prepare-assets online-status [--base PATH] [--json]

probe/prepare/validate accept authorized, already extracted inputs.
online/online-status delegate to tools/prepare_from_update.py.
```

### `tools/fetch_firmware.sh` (legacy download-only)

```sh
tools/fetch_firmware.sh [destination]
# Downloads + verifies the tar into firmware/w4-44.07.33.32/ (resumable).
# For the full pipeline, use tools/prepare_from_update.py instead.
```
