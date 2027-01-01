<div align="center">

<img src="packaging/assets/icon.png" alt="PSA NAC Emulator icon" width="88" />

<h1>PSA NAC Emulator</h1>

<p>
  <b>Run a real Peugeot / PSA NAC Wave 4 infotainment unit on your Mac or Linux PC.</b>
  <br>
  Boots the unmodified ARM Linux kernel, <code>systemd</code>, Wayland compositor, and Qt5 apps on a patched QEMU 11.1.4 i.MX6 model.
</p>

<p>
  <a href="#download">Download</a>
  <span> · </span>
  <a href="#getting-started">Getting Started</a>
  <span> · </span>
  <a href="#status">Status</a>
  <span> · </span>
  <a href="#developers">Developers</a>
  <span> · </span>
  <a href="#credits">Credits</a>
</p>

</div>

<p align="center">
  <img src="docs/img/home-carousel.png" alt="NAC Wave 4 six-tile HOME carousel" width="100%" />
</p>

<p align="center">
  <img src="docs/img/climate.png" alt="Climate control UI" width="49%" />
  <img src="docs/img/settings.png" alt="Settings and user profiles UI" width="49%" />
</p>

<p align="center">
  <sub>Unmodified 1920×720 frames rendered directly by the shipped head-unit software inside the emulator. No firmware, keys, or proprietary assets are included in this repository.</sub>
</p>

<details>
<summary><b>Rune launcher</b> — native desktop companion (Main &amp; guided asset setup)</summary>

<p align="center">
  <img src="docs/img/rune-main.png" alt="Rune launcher main view" width="49%" />
  <img src="docs/img/rune-setup.png" alt="Rune launcher guided asset setup view" width="49%" />
</p>

</details>

---

## Download

Pick the installer for your machine. Each release package bundles the **native Rune/Rust launcher** (no Python required) and our patched **QEMU 11.1.4** binary.

| Platform | Package | Install |
| --- | --- | --- |
| **macOS** (Apple Silicon) | [PSA-NAC-Emulator-macos-arm64.dmg](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-macos-arm64.dmg) | Drag **PSA NAC Emulator.app** into **Applications** |
| **Linux** (x86_64) | [PSA-NAC-Emulator-linux-x86_64.AppImage](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-linux-x86_64.AppImage) | `chmod +x` and run |
| **Linux** (aarch64) | [PSA-NAC-Emulator-linux-aarch64.AppImage](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-linux-aarch64.AppImage) | `chmod +x` and run |

<details>
<summary>Raw patched QEMU 11.1.4 archives & checksums</summary>

- [nac-qemu-macos-arm64.tar.gz](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/nac-qemu-macos-arm64.tar.gz)
- [nac-qemu-linux-x86_64.tar.gz](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/nac-qemu-linux-x86_64.tar.gz)
- [nac-qemu-linux-aarch64.tar.gz](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/nac-qemu-linux-aarch64.tar.gz)
- [SHA256SUMS.txt](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/SHA256SUMS.txt)

Extract into `$HOME` (`tar -xzf nac-qemu-<platform>.tar.gz -C "$HOME"`) to install into `~/nac-qemu-native`. Runtime libraries: `brew install glib pixman` on macOS, or `sudo apt install libglib2.0-0t64 libpixman-1-0 libsdl2-2.0-0 libpulse0` on Ubuntu 24.04+.

</details>

---

## Quick start

The desktop release supports **macOS on Apple Silicon** and **Linux on x86_64 or aarch64**. Windows and Intel Macs are outside the current support matrix.

### 1. Open the launcher

- **macOS:** Open the DMG from [Download](#download), drag **PSA NAC Emulator.app** into **Applications**, and open it. On first launch, macOS may require **System Settings → Privacy & Security → Open Anyway**.
- **Linux:** Run `uname -m` if you’re unsure which AppImage to download. In the directory containing the download, make the matching file executable and run it. For x86_64, use the commands below. For ARM64, use the filename ending in `linux-aarch64.AppImage`. [Download](#download)

  ```sh
  chmod +x PSA-NAC-Emulator-linux-x86_64.AppImage
  ./PSA-NAC-Emulator-linux-x86_64.AppImage
  ```

### 2. Prepare or choose your NAC assets

You have two options:

- **Online pipeline (recommended):** click **Set up assets** → set an **Output** folder → click **Download && prepare from official update**. This downloads the official public Wave 4 update tar (~6.3 GB), verifies it, decrypts the SWL files with the public community key, unpacks the UBIFS rootfs, and prepares everything automatically. Requires `python3`, `openssl`, `curl`, and `ubi_reader` (`pip3 install ubi_reader`). Takes 30–60 minutes.
- **Existing extracted tree:** click **Prepare…** (or **Set up assets**), choose the source folder containing `firmware/w4-44.07.33.32/` with its `extract/` and `unpacked/` trees, choose a separate empty output folder, then click **Prepare assets**.
- **Already prepared:** click **Choose…** and select the folder containing `firmware/`, `emulator-rt/`, and `tools/` together.

The default output is `$HOME/PSA-NAC-Assets`. Preparation never modifies the source. Missing proprietary runtime payloads are reported rather than fabricated. See the [complete setup guide](docs/DUMP.md) for step-by-step instructions, CLI usage, prerequisites, and troubleshooting.

### 3. Launch

Leave the architecture on **Native (Full Fidelity)** (the default, working mode), then click **Launch**. Allow several minutes for the first cold boot to reach the home screen. QEMU snapshot mode preserves the base firmware image.

> **Fast mode** is experimental: the `1920×720` welcome frame is verified, while interactive HOME navigation and touch input are still a work in progress.

---

## Status

| Area | Status | Notes |
| --- | :---: | --- |
| **Graphics & Display** | Working | 100% hardware-offloaded 2D (`nac-gal2d`) on macOS Cocoa and Linux SDL2 |
| **Cold Boot & Snapshots** | Working | ~5 min cold boot on Apple Silicon TCG, ~4 s resume via `savevm` / `loadvm` |
| **Shipped HMI Apps** | Partial | All 7 apps have rendered real pixels (Radio, Climate, Drive, Phone, Apps, Settings, Nav); intermittent black-centre surface race and single-boot 6/6 still open |
| **Radio & USB Media** | Working | Live FM UI, presets/list/tuning, and USB MP3 indexing via `--usb-mp3`; live audio sink routing still in progress |
| **Connectivity & Nav** | Partial | Bluetooth, Wi-Fi, CarPlay, and Nav D-Bus services start cleanly; Phone UI still shows disconnected; CarPlay stays dim without a device; map tiles need owner `PSA.NKS` |
| **Controls & Cockpit** | Partial | 18 steering-wheel/front-panel/rotary controls, 6 BSI callbacks, and ported PySide6 `cockpit/` UI with paced CAN bridge; not yet live-boot verified |
| **Compat Shims** | Added | `vlowstub`, gyro sleep clamp, `luc` compat, ERG default fallback, `SensorDataTx` probe, and opt-in `--light` flag; guest-boot verification pending |
| **Fast Mode (Usermode)** | Experimental | `1920×720` welcome frame verified; interactive HOME and touch input still WIP |
| **Platform** | Open | Live Linux SDL2 re-verification pending |

> **Scope:** `vehicle_tested=false`, `installable=false` — desktop emulation and emulator evidence only.

---

## Developers

### Build from source

```sh
# 1. Build patched QEMU 11.1.4 into ~/nac-qemu-native
sh tools/build_qemu_native.sh

# 2. Check prerequisites and run offline tests (no QEMU booted)
python3 tools/check_assets.py --doctor
sh tools/check_host.sh

# 3. Boot interactively through the gate
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full
```

Common flags: `--light`, `--scale 2`, `--audio-live`, `--usb-mp3 ./music`, `--nav-map ./owner-map.img`, `--headless`, `--savevm DIR`, `--loadvm DIR`, `--help`.

### CarPlay & Android Auto

- **Optional `f-io/LIVI` desktop integration:** the Rune launcher can supervise a local LIVI desktop session when installed. No LIVI software, MFi certificates, or keys are bundled.
- **User-supplied local MFi identity:** provide your own local `.p7b` certificate and `.pk8` private key paths in the launcher settings or via `NAC_CARPLAY_MFI_CERT` and `NAC_CARPLAY_MFI_KEY`.
- **macOS:** wireless CarPlay requires **LIVI Link**; USB passthrough is disabled on macOS because `IOUSBHost`/`usbmuxd` may retain devices.
- **Linux USB passthrough (opt-in):** use `lsusb` to identify a single phone or adapter. With `libusb` support built into QEMU and user access to the device, append `--usb-host VID:PID` (four hex digits each) to the gated native command above. Preview offline with `sh run-native-qemu.sh --print-config --usb-host 18d1:2d00`. Connect only one matching device; the guest has direct access outside disk snapshot protection. This forces a cold boot and reserves `usb-bus.0` (omit USB audio, USB media, navigation images, and VM save/load). Android Open Accessory mode can change the USB ID on reconnect.


The desktop uses Cocoa on macOS and SDL2 on Linux. Headless mode is optional on Linux: the desktop defaults to SDL2 when a display is available (`DISPLAY` or `WAYLAND_DISPLAY`), and `--headless` only disables the window. `--savevm` / `--loadvm` work on both macOS and Linux (Linux supports an SDL2 window or `--headless`); snapshots are tied to the host OS, architecture, and QEMU build. Set `NAC_ASSETS` to the directory containing your firmware and staged tools. For optional quick controls, install `python3-tk` on Linux and run `/usr/bin/python3 tools/nac_quick_buttons.py`.

### Launchers & Packaging

Each package carries its release’s patches. The launcher checks the selected QEMU executable and the patch hashes before launch. If the build record is missing or differs, **Rebuild QEMU** installs a matching local build in `~/nac-qemu-native`. The build uses a separate source cache for each patch set. Install an updated app to receive newer patches.

Emulator evidence only.


- **Native Rune/Rust launcher (default):** `cargo build --release --manifest-path launcher-rune/Cargo.toml`
- **Native GPUI/Rust launcher (fallback):** `cargo build --release --manifest-path launcher-rs/Cargo.toml`
- **Python/PySide6 launcher:** `python3 -m launcher.main` *(optional; requires `PySide6`)*
- **Desktop installers:** see [packaging/README.md](packaging/README.md) (`build_dmg.sh`, `build_appimage.sh`)
- **Cockpit UI (PySide6):** see [cockpit/PORT.md](cockpit/PORT.md)

### Host requirements

- **macOS:** `brew install e2fsprogs` (plus `glib pixman meson ninja pkg-config create-dmg` to build QEMU & `.dmg`).
- **Linux:** `e2fsprogs`, `libsdl2-dev`, `libpulse-dev` (with PulseAudio/PipeWire-pulse for `--audio-live`).
- **Firmware & tools:** use the **online pipeline** (`python3 tools/prepare_from_update.py all --output ~/PSA-NAC-Assets`) or **Prepare…** in the launcher to assemble a separate asset root from the official public update. Requires `python3`, `openssl`, `curl`, `ubi_reader` (`pip3 install ubi_reader`), `dtc`, and `cpio`. See [docs/DUMP.md](docs/DUMP.md) for the full guide.

---

## Credits

This emulator stands on the shoulders of the PSA/NAC reverse-engineering and emulation community. Below is an accurate accounting of what this repo borrows, references, or vendors.

<details>
<summary><b>Full credits</b> — click to expand</summary>

### Ported or directly used code/data

- **[DrumSlayers/psa-nac-emulator](https://github.com/DrumSlayers/psa-nac-emulator)** (GPL-3.0-or-later) — the `cockpit/` UI was ported from this project, along with button/rotary `EHnetFlux` mappings, climate signal fixes, ERG registry default fallback, `vlowstub` / gyro sleep / `luc` compat shims, the `--light` cold-boot profile concept, and AA/cluster/sensors protocol references. See `cockpit/PORT.md` and `cockpit/NOTICE.md`.
- **[prototux/PSA-RE](https://github.com/prototux/PSA-RE)** (Apache-2.0) — CAN signal names, scales, and enumerations used in `cockpit/can-table.txt`, `cockpit/usdt-table.txt`, `cockpit/signals.py`, and `cockpit/cirocco.py`, reformatted from its frame database. Dual-licensed in `cockpit/LICENSES/Apache-2.0.txt`.
- **[lloesche/nactwin](https://github.com/lloesche/nactwin)** (MIT, protocol reference only) — Wave 2 offline CAN/protocol reference fixtures in `tools/protocols/nactwin_can_ref.py`. No nactwin code, QEMU patches, or kernel patches are bundled. See `docs/NACTWIN-REFERENCE.md`.

### Vendored in `repos/` (see `repos/VENDORED.md` for commits and licenses)

- **[mxtpasontop/psa_NAC-emulator](https://github.com/mxtpasontop/psa_NAC-emulator)** (MIT) — early QEMU/offscreen reference; `tools/dtb.py` and `render-packages.json` (deb list also in `emulator-rt/debs`).
- **[ludwig-v/psa-nac-firmware-reverse-engineering](https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering)** — firmware/SWL reverse-engineering notes and tools. The WAVE4 decryption key is fetched at runtime from this repo's `Firmware_Keys/WAVE4/` directory; the SWL decrypt workflow mirrors its `Scripts/decrypt_SWL.sh`.
- **[onekey-sec/ubi_reader](https://github.com/onekey-sec/ubi_reader)** (GPL-3.0) — pure-Python UBIFS extraction used by the firmware unpacking pipeline (`tools/prepare_from_update.py`).
- **[jcmfernandes/psa-nac-usbserial-overflow](https://github.com/jcmfernandes/psa-nac-usbserial-overflow)** — USB serial overflow hardware entry-point research. Previously vendored; moved to the private `nac-exploit-lab` repo on 2026-11-28.
- **[zeld/psa-update](https://github.com/zeld/psa-update)** — PSA/NAC update tooling reference.
- **[Steprant/peugeot-nac-android-auto-fullscreen](https://github.com/Steprant/peugeot-nac-android-auto-fullscreen)** — Android Auto fullscreen candidate; staged r3 bytes in `emulator-rt/build/aa-candidate/r3`.
- Additional vendored reference repos: `ludwig-v/psa-seedkey-algorithm`, `ludwig-v/arduino-psa-diag`, `ludwig-v/arduino-psa-nac_rcc_cirocco`, `HugoOliveira2/PSA-RCC-AIO`, `morcibacsi/psa-nac-browser-experiment`, `hjertmann/nac-infotainment-updater`, `plagu-fin/stellantis-config-messer`.

### Referenced / background only (not copied)

- **[ludwig-v/open-my-nac](https://github.com/ludwig-v/open-my-nac)** — ESP32-S3-based NAC rooting method; background for hardware entry-point research.
- **[Omelnyk55/nac_unchained](https://github.com/Omelnyk55/nac_unchained)** — NAC add-on features ecosystem; referenced in `cockpit/` docs for on-car behavior context (e.g., cluster CAN codes).
- **[smeukinou/AugmentedNacWave4](https://github.com/smeukinou/AugmentedNacWave4)** — NAC Wave4 enhancements collection; background reference.
- **[morcibacsi/psa-nac-toolbox](https://github.com/morcibacsi/psa-nac-toolbox)** — NAC tools and apps; background reference.
- **[bogdancraciun67/nac-garage](https://github.com/bogdancraciun67/nac-garage)** — NAC Wave4 dashboard app (built on nac_unchained); background reference.

### Runtime and desktop libraries

- **[QEMU](https://www.qemu.org/) 11.1.4** (GPL-2.0) — patched i.MX6 system emulator; 10 local patches in `tools/patches/` (LCDIF, nac-gal2d 2D offload, GPT 3 MHz, USB audio, VUC sync, etc.).
- **[Rune](https://github.com/anomalyco/rune)** — GPU-rendered Rust UI framework powering the native `launcher-rune/` desktop app.
- **[Rust](https://www.rust-lang.org/)** — systems language for `launcher-rune/`, `launcher-rs/` (GPUI fallback), and the `psa-nac-prepare-assets` boot-image tool.
- **[PySide6](https://www.qt.io/qt-for-python)** (LGPL-3.0) — `cockpit/` desktop UI and the optional Python launcher (`launcher/`).
- **[OpenSSL](https://www.openssl.org/)** (Apache-2.0) — SWL decryption in the asset preparation pipeline (`tools/prepare_from_update.py`).

</details>

---

## License & Disclaimer

Licensed under **[GPL-3.0-or-later](LICENSE)**.

Not affiliated with, endorsed by, or supported by Stellantis, PSA, Peugeot, Citroën, DS Automobiles, Opel, Vauxhall, Continental, Google, or Apple. No firmware, keys, certificates, or proprietary assets are redistributed. `vehicle_tested=false`, `installable=false` (emulator-only; not for installation on vehicle hardware).
