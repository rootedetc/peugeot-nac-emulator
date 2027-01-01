<div align="center">

<img src="packaging/assets/icon.png" alt="PSA NAC Emulator icon" width="84" />

<h1>PSA NAC Emulator</h1>

<p>
  <b>Run a real Peugeot / PSA NAC Wave 4 infotainment unit on your Mac or Linux PC.</b>
  <br />
  Unmodified ARM Linux kernel, <code>systemd</code>, Wayland, and Qt5 apps on patched QEMU 11.1.4.
</p>

<p>
  <a href="https://github.com/rootedetc/psa-nac-emulation/releases/tag/v0.8.0"><img src="https://img.shields.io/badge/release-v0.8.0-1d4ed8?style=flat-square" alt="Release v0.8.0" /></a>
  <img src="https://img.shields.io/badge/platform-macOS%20ARM64%20%7C%20Linux%20x86__64%20%2F%20aarch64-334155?style=flat-square" alt="Supported platforms" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-16a34a?style=flat-square" alt="License GPL-3.0-or-later" /></a>
</p>

<p>
  <a href="#download">Download</a>
  &nbsp;·&nbsp;
  <a href="#quick-start">Quick Start</a>
  &nbsp;·&nbsp;
  <a href="#modes">Modes</a>
  &nbsp;·&nbsp;
  <a href="#features">Features</a>
  &nbsp;·&nbsp;
  <a href="#carplay--android-auto">CarPlay &amp; AA</a>
  &nbsp;·&nbsp;
  <a href="#build-from-source">Build</a>
  &nbsp;·&nbsp;
  <a href="#credits">Credits</a>
</p>

</div>

---

## Screenshots

### Emulator running (`1920×720`)

<p align="center">
  <img src="docs/img/home-carousel.png" alt="PSA NAC Wave 4 six-tile HOME carousel running in the emulator" width="100%" />
</p>

<p align="center">
  <img src="docs/img/climate.png" alt="NAC Wave 4 Climate control screen running in the emulator" width="49%" />
  <img src="docs/img/settings.png" alt="NAC Wave 4 Settings and user profiles screen running in the emulator" width="49%" />
</p>

<p align="center">
  <sub>Genuine 1920×720 frames rendered directly by the shipped head-unit software. No firmware, keys, or proprietary assets are bundled.</sub>
</p>

### Desktop launcher (`v0.8.0`)

<table align="center">
  <tr>
    <th width="33%">Home</th>
    <th width="33%">Controls</th>
    <th width="33%">Settings</th>
  </tr>
  <tr>
    <td valign="top"><img src="docs/img/rune-main.png" alt="Rune launcher Home screen" width="100%" /></td>
    <td valign="top"><img src="docs/img/rune-controls.png" alt="Rune launcher Controls screen with front panel, steering wheel, and BSI climate controls" width="100%" /></td>
    <td valign="top"><img src="docs/img/rune-settings.png" alt="Rune launcher Settings screen with CarPlay, Android Auto, and MFi certificate and key pickers" width="100%" /></td>
  </tr>
</table>

<details>
<summary><b>More views</b> — Unified workspace, asset setup, and Fast mode welcome frame</summary>

<br />

<p align="center">
  <img src="docs/img/rune-workspace.png" alt="Rune launcher unified 1280×780 workspace with display bezel, BSI telemetry, quick controls, and selectable Logs drawer" width="100%" />
  <br />
  <sub>Unified <code>1280×780</code> workspace (display bezel, BSI telemetry, quick controls, selectable/copyable Logs drawer)</sub>
</p>

<p align="center">
  <img src="docs/img/rune-setup.png" alt="Rune launcher Asset setup view" width="49%" />
  <img src="docs/img/fast-welcome.png" alt="Experimental Fast mode 1920×720 Peugeot welcome frame" width="49%" />
  <br />
  <sub>Left: guided Asset setup · Right: experimental Fast mode <code>1920×720</code> welcome frame (interactive HOME still WIP)</sub>
</p>

</details>

---

## Download

Each release bundles the **native Rune/Rust launcher** (no Python required) and patched **QEMU 11.1.4**.

| Platform | Package | Install |
| --- | --- | --- |
| **macOS** (Apple Silicon) | [PSA-NAC-Emulator-macos-arm64.dmg](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-macos-arm64.dmg) | Drag **PSA NAC Emulator.app** into **Applications** |
| **Linux** (`x86_64`) | [PSA-NAC-Emulator-linux-x86_64.AppImage](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-linux-x86_64.AppImage) | `chmod +x` and run |
| **Linux** (`aarch64`) | [PSA-NAC-Emulator-linux-aarch64.AppImage](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-linux-aarch64.AppImage) | `chmod +x` and run |

> Windows and Intel Macs are outside the current support matrix. On macOS, first launch may require **System Settings → Privacy & Security → Open Anyway**.

<details>
<summary>Raw patched QEMU 11.1.4 archives &amp; checksums</summary>

- [nac-qemu-macos-arm64.tar.gz](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/nac-qemu-macos-arm64.tar.gz)
- [nac-qemu-linux-x86_64.tar.gz](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/nac-qemu-linux-x86_64.tar.gz)
- [nac-qemu-linux-aarch64.tar.gz](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/nac-qemu-linux-aarch64.tar.gz)
- [SHA256SUMS.txt](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/SHA256SUMS.txt)

Extract into `$HOME` (`tar -xzf nac-qemu-<platform>.tar.gz -C "$HOME"`) to install into `~/nac-qemu-native`. Runtime libraries: `brew install glib pixman` on macOS, or `sudo apt install libglib2.0-0t64 libpixman-1-0 libsdl2-2.0-0 libpulse0` on Ubuntu 24.04+.

</details>

---

## Quick Start

1. **Open the launcher** from [Download](#download). On Linux, run `chmod +x PSA-NAC-Emulator-linux-*.AppImage && ./PSA-NAC-Emulator-linux-*.AppImage`.
2. **Set up your NAC assets** — choose **Set up automatically** and point **Output** to a folder (default `~/PSA-NAC-Assets`). The guided pipeline downloads the official public Wave 4 update (~6.3 GB), verifies SHA-256, decrypts with the public community key (fetched at runtime, never bundled), unpacks the UBIFS rootfs, and shows live progress (`% | GB | MB/s | ETA`). Alternatively, select an already-extracted Wave 4 tree or an already-prepared folder. See [docs/DUMP.md](docs/DUMP.md) for the full guide and CLI usage.
3. **Launch in Native mode** (the recommended default). Allow ~5 minutes for the first cold boot; subsequent snapshot resumes take ~4 seconds. QEMU runs in snapshot mode so base firmware images stay untouched.

> **Fast mode** is experimental: the `1920×720` welcome frame is verified, while interactive HOME navigation, touch input, and packaged startup are still a work in progress.

---

## Modes

| Mode | Fidelity | Measured boot | Best for | Status |
| --- | --- | --- | --- | --- |
| **Native · Full OS** *(default)* | Full ARMv7 kernel, `systemd`, Wayland, Qt5 apps | **~5 min** (`297–380 s`) | Complete head-unit emulation & testing | Working |
| **Native · Light** (`--light`) | Full stack minus SWL installer & MirrorLink | Faster cold boot | Lighter day-to-day testing | Available *(opt-in)* |
| **Native · Resume** (`--loadvm`) | Restores saved full-stack VM state | **~4 s** (`3.7–4.3 s`) | Instant restarts to HOME | Working |
| **Fast · Hybrid** (`fast-usermode`) | Usermode hybrid (`HVF`/`KVM` + Wayland) | **~38 s** to welcome | Experimental fast-boot R&D | Experimental *(welcome frame only)* |

---

## Features

- **Unified `1280×780` workspace** — embedded `1920×720` RFB/VNC display with Retina pointer mapping and `DesktopSize` resize, auto-started BSI telemetry, quick controls, and a collapsible, selectable/copyable Logs drawer with spam filtering.
- **Hardware-offloaded 2D graphics** — 100% `nac-gal2d` offload (`sw=0`) on macOS Cocoa and Linux SDL2 *(live Linux SDL2 re-verify pending)*.
- **Full head-unit app stack** — all 7 shipped apps have rendered real pixels (FM Radio, Climate, Drive, Phone, Apps, Settings, Navigation). *Intermittent black-centre surface race and single-boot 6/6 remain open.*
- **Radio, media & audio** — live FM UI with presets/list/tuning, USB MP3 stick mounting (`--usb-mp3`), and live audio support (`--audio-live`). *Interactive sink routing still in progress.*
- **Controls & BSI/CAN simulation** — 18 front-panel and steering-wheel keys, rotary knobs, climate toggles, and live CAN/BSI frame loop (plus optional PySide6 `cockpit/` UI).
- **Merged Tux boot splash** — classic Linux Tux logo paired with a scrolling `[  OK  ]` / `[FAILED]` console and progress bar on `1920×720` `/dev/fb0`, handing off cleanly on the first non-black HMI frame.
- **Snapshots & user hooks** — fast `savevm`/`loadvm` state resume and opt-in RAM-only `--guest-hook` scripts run after boot without modifying firmware bytes.
- **Patch verification** — launcher validates QEMU binary and `tools/patches/*.patch` hashes before launch and offers one-click **Rebuild QEMU** when out of date.

---

## CarPlay & Android Auto

- **Optional `f-io/LIVI` desktop backend** — launch and supervise a local LIVI session from **Settings → CarPlay & Android Auto** (runs in a separate host window; user-installed). No LIVI binaries, certificates, or keys are bundled.
- **User-supplied MFi identity** — choose your own local `.p7b` certificate and `.pk8` private key in Settings (or via `NAC_CARPLAY_MFI_CERT` and `NAC_CARPLAY_MFI_KEY`). Paths are DER-header validated locally and never logged or committed.
- **Wireless & USB notes**
  - **macOS:** wireless CarPlay requires **LIVI Link**; direct USB passthrough is disabled because `IOUSBHost`/`usbmuxd` can retain devices.
  - **Linux (opt-in):** pass `--usb-host VID:PID` (four hex digits each) on a native cold boot with `libusb` support and exclusive device access. Reserves `usb-bus.0` (omit USB audio, USB media, nav images, and VM save/load). Preview offline with `sh run-native-qemu.sh --print-config --usb-host 18d1:2d00`.
- **Protocol harnesses** — `tools/carplay_phone_sim.py` (see [tools/carplay-wireless-harness/README.md](tools/carplay-wireless-harness/README.md)) and `tools/aa_harness.py`.

---

## Build from Source

```sh
# 1. Build patched QEMU 11.1.4 into ~/nac-qemu-native
sh tools/build_qemu_native.sh

# 2. Verify prerequisites and run offline checks (no QEMU booted)
python3 tools/check_assets.py --doctor
sh tools/check_host.sh

# 3. Boot interactively through the gate
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full
```

Common flags: `--light`, `--scale 2`, `--audio-live`, `--usb-mp3 ./music`, `--nav-map ./owner-map.img`, `--headless`, `--savevm DIR`, `--loadvm DIR`, `--guest-hook DIR`, `--help`.

### Launchers & packaging

| Component | Command / doc |
| --- | --- |
| **Rune launcher** *(default)* | `cargo build --release --manifest-path launcher-rune/Cargo.toml` |
| **GPUI launcher** *(fallback)* | `cargo build --release --manifest-path launcher-rs/Cargo.toml` |
| **Python launcher** *(optional)* | `python3 -m launcher.main` *(requires `PySide6`)* |
| **Installers** (`.dmg` / `.AppImage`) | [packaging/README.md](packaging/README.md) |
| **Cockpit UI** (`PySide6`) | [cockpit/PORT.md](cockpit/PORT.md) |
| **Fast mode notes** | [docs/FAST-USERMODE.md](docs/FAST-USERMODE.md) |
| **GLES bridge notes** | [docs/GLES-BRIDGE.md](docs/GLES-BRIDGE.md) |

### Host prerequisites

- **macOS:** `brew install e2fsprogs` *(plus `glib pixman meson ninja pkg-config create-dmg` to build QEMU & `.dmg`)*.
- **Linux:** `e2fsprogs`, `libsdl2-dev`, `libpulse-dev` *(plus PulseAudio/PipeWire-pulse for `--audio-live`)*.
- **Asset pipeline:** `python3`, `openssl`, `curl`, `ubi_reader` (`pip3 install ubi_reader`), `dtc`, `cpio`, and Rust (`cargo`).

---

## Credits

This emulator stands on the shoulders of the PSA/NAC reverse-engineering and emulation community.

<details>
<summary><b>Full credits &amp; attributions</b> — click to expand</summary>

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

- **[QEMU](https://www.qemu.org/) 11.1.4** (GPL-2.0) — patched i.MX6 system emulator; 10 local patches in `tools/patches/` (LCDIF, `nac-gal2d` 2D offload, GPT 3 MHz, USB audio, VUC sync, etc.).
- **[Rune](https://github.com/anomalyco/rune)** — GPU-rendered Rust UI framework powering the native `launcher-rune/` desktop app.
- **[Rust](https://www.rust-lang.org/)** — systems language for `launcher-rune/`, `launcher-rs/` (GPUI fallback), and the `psa-nac-prepare-assets` boot-image tool.
- **[PySide6](https://www.qt.io/qt-for-python)** (LGPL-3.0) — `cockpit/` desktop UI and the optional Python launcher (`launcher/`).
- **[OpenSSL](https://www.openssl.org/)** (Apache-2.0) — SWL decryption in the asset preparation pipeline (`tools/prepare_from_update.py`).

</details>

---

## Status & Disclaimer

- **`vehicle_tested=false`**, **`installable=false`** — desktop emulation and emulator evidence only; not for installation on vehicle hardware.
- No firmware, keys, certificates, or proprietary assets are redistributed in this repository.
- Not affiliated with, endorsed by, or supported by Stellantis, PSA, Peugeot, Citroën, DS Automobiles, Opel, Vauxhall, Continental, Google, or Apple.
- Licensed under **[GPL-3.0-or-later](LICENSE)**.
