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

<p align="center">
  <img src="docs/img/rune-workspace.png" alt="PSA NAC Wave 4 running live inside the Rune desktop workspace" width="100%" />
</p>

<p align="center">
  <sub>Genuine 1920×720 frame rendered live by the shipped head-unit software inside the Rune desktop workspace. No firmware, keys, or proprietary assets are bundled.</sub>
</p>

<table align="center">
  <tr>
    <th width="50%">Home</th>
    <th width="50%">Guided setup</th>
  </tr>
  <tr>
    <td valign="top"><img src="docs/img/rune-main.png" alt="Rune launcher Home screen" width="100%" /></td>
    <td valign="top"><img src="docs/img/rune-setup.png" alt="Rune launcher Guided asset setup with automatic firmware download" width="100%" /></td>
  </tr>
</table>

---

## Download

Each release bundles the **native Rune/Rust launcher** (no Python required) and patched **QEMU 11.1.4**.

| Platform | Package | Install |
| --- | --- | --- |
| **macOS** (Apple Silicon) | [PSA-NAC-Emulator-macos-arm64.dmg](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-macos-arm64.dmg) | Drag **PSA NAC Emulator.app** into **Applications** |
| **Linux** (`x86_64`) | [PSA-NAC-Emulator-linux-x86_64.AppImage](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-linux-x86_64.AppImage) | `chmod +x` and run |
| **Linux** (`aarch64`) | [PSA-NAC-Emulator-linux-aarch64.AppImage](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-linux-aarch64.AppImage) | `chmod +x` and run |

> Windows and Intel Macs are outside the current support matrix. On macOS, first launch may require **System Settings → Privacy & Security → Open Anyway**.

---

## Quick Start

1. **Download and open** the app for your platform above.
2. **Click _Set up automatically_.** The app downloads the firmware (~6.3 GB), unpacks it, and gets everything ready inside `~/PSA-NAC-Assets` (or pick your own folder). See [docs/DUMP.md](docs/DUMP.md) if you already have files or prefer the CLI.
3. **Click _Launch_.** First boot takes about 5 minutes; later snapshot resumes take ~4 seconds.

> **Fast mode** is experimental — it reaches the welcome screen, while full navigation and touch are still being worked on.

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

- **All-in-one window** — live `1920×720` touchscreen display, car controls, BSI readout, and copyable logs in one place.
- **Built-in apps** — FM Radio, Climate, Drive, Phone, Apps, Settings, and Navigation.
- **Car controls & climate** — front-panel buttons, steering-wheel keys, rotary knobs, and live BSI/CAN simulation.
- **Audio & USB media** — live audio output and USB MP3 folder mounting.
- **Fast restarts** — save and resume snapshots in ~4 seconds, plus optional guest scripts that don't touch your firmware files.
- **Boot progress** — Tux boot splash with live startup progress before the main screen appears.

---

## CarPlay & Android Auto

CarPlay and Android Auto are optional and not bundled with any Apple/Google files or keys.

- **LIVI support:** Start and stop a local [f-io/LIVI](https://github.com/f-io/LIVI) desktop session from **Settings → CarPlay & Android Auto** (you install LIVI yourself).
- **Your own MFi files:** Select local `.p7b` certificate and `.pk8` key files in Settings (or pass `NAC_CARPLAY_MFI_CERT` and `NAC_CARPLAY_MFI_KEY`). Files stay on your machine.
- **USB & wireless:** On **macOS**, wireless CarPlay requires a **LIVI Link** dongle. On **Linux**, you can pass a USB device through with `--usb-host VID:PID`.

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

## Disclaimer

- No firmware, keys, certificates, or proprietary assets are redistributed in this repository.
- Not affiliated with, endorsed by, or supported by Stellantis, PSA, Peugeot, Citroën, DS Automobiles, Opel, Vauxhall, Continental, Google, or Apple.
- Licensed under **[GPL-3.0-or-later](LICENSE)**.
