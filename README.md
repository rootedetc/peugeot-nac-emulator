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

---

## Download

Pick the installer for your machine. Each package bundles the **native GPUI/Rust launcher** (no Python required) and our patched **QEMU 11.1.4** binary.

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

## Getting Started

1. **Install the app** from [Download](#download). On macOS, first launch of an ad-hoc build may require **right-click → Open** (or **System Settings → Privacy & Security → Open Anyway**).
2. **Select your firmware dump** — this repo includes no proprietary files. Point the launcher at your own local dump (`firmware/w4-44.07.33.32` and staged assets). Your firmware image stays read-only (`snapshot=on`).
3. **Click Launch** — open **Settings** inside the launcher to toggle live audio, `--light` mode, fit-to-screen scaling, USB MP3 folder, navigation map image, memory (`1G / 2G / 4G`), or snapshots.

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
| **Platform & Vehicle** | Open | Live Linux SDL2 re-verification pending; not tested on a real car (`vehicle_tested=false`, `installable=false`) |

---

## Developers

### Build from source

```sh
# 1. Build patched QEMU 11.1.4 into ~/nac-qemu-native
export QEMU_SRC=/tmp/nac-native-11.1.4
sh tools/build_qemu_native.sh

# 2. Check prerequisites and run offline tests (no QEMU booted)
python3 tools/check_assets.py --doctor
sh tools/check_host.sh

# 3. Boot interactively through the gate
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full
```

Common flags: `--light`, `--scale 2`, `--audio-live`, `--usb-mp3 ./music`, `--nav-map ./owner-map.img`, `--headless`, `--savevm DIR`, `--loadvm DIR`, `--help`.

### Launchers & Packaging

- **Native GPUI/Rust launcher:** `cargo build --release --manifest-path launcher-rs/Cargo.toml`
- **Python/PySide6 launcher:** `python3 -m launcher.main` *(optional; requires `PySide6`)*
- **Desktop installers:** see [packaging/README.md](packaging/README.md) (`build_dmg.sh`, `build_appimage.sh`)
- **Cockpit UI (PySide6):** see [cockpit/PORT.md](cockpit/PORT.md)

### Host requirements

- **macOS:** `brew install e2fsprogs` (plus `glib pixman meson ninja pkg-config create-dmg` to build QEMU & `.dmg`).
- **Linux:** `e2fsprogs`, `libsdl2-dev`, `libpulse-dev` (with PulseAudio/PipeWire-pulse for `--audio-live`).
- **Firmware & tools:** your own `firmware/w4-44.07.33.32`, staged assets under `emulator-rt/guest`, pinned Zig under `tools/zig`, `dtc`, and `cpio`.

---

## Credits

This project builds on and learned from open-source reverse-engineering and emulation work across the PSA/Stellantis community:

- **[DrumSlayers/psa-nac-emulator](https://github.com/DrumSlayers/psa-nac-emulator)** (`GPL-3.0-or-later`) — major inspiration and source of ported `cockpit/` UI, button/rotary `EHnetFlux` mappings, climate signal fixes, ERG registry default fallback, `vlowstub` / gyro sleep / `luc` compat shims, `--light` profile, and AA/cluster/sensors protocol references.
- **[prototux/PSA-RE](https://github.com/prototux/PSA-RE)** — CAN signal names, scales, and tables (dual-licensed in `cockpit/`).
- **[mxtpasontop/psa_NAC-emulator](https://github.com/mxtpasontop/psa_NAC-emulator)** — early QEMU/offscreen reference.
- **[ludwig-v/open-my-nac](https://github.com/ludwig-v/open-my-nac)**, **[psa-nac-firmware-reverse-engineering](https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering)**, **[psa-seedkey-algorithm](https://github.com/ludwig-v/psa-seedkey-algorithm)**, **[arduino-psa-diag](https://github.com/ludwig-v/arduino-psa-diag)**, **[arduino-psa-nac_rcc_cirocco](https://github.com/ludwig-v/arduino-psa-nac_rcc_cirocco)** — foundational NAC/RCC/CIROCCO tooling and documentation.
- **[Omelnyk55/nac_unchained](https://github.com/Omelnyk55/nac_unchained)** & **[Steprant/peugeot-nac-android-auto-fullscreen](https://github.com/Steprant/peugeot-nac-android-auto-fullscreen)** — NAC modding and Android Auto fullscreen research.
- **[HugoOliveira2/PSA-RCC-AIO](https://github.com/HugoOliveira2/PSA-RCC-AIO)**, **[morcibacsi/psa-nac-browser-experiment](https://github.com/morcibacsi/psa-nac-browser-experiment)**, **[hjertmann/nac-infotainment-updater](https://github.com/hjertmann/nac-infotainment-updater)**, **[zeld/psa-update](https://github.com/zeld/psa-update)**, **[plagu-fin/stellantis-config-messer](https://github.com/plagu-fin/stellantis-config-messer)**, **[onekey-sec/ubi_reader](https://github.com/onekey-sec/ubi_reader)** — community telecoding, update, browser, and UBIFS tooling.
- **[QEMU](https://www.qemu.org/)**, **[GPUI](https://www.gpui.rs/)** (Zed), **[Zig](https://ziglang.org/)**, and **[minimp3](https://github.com/lieff/minimp3)** (CC0).

---

## License & Disclaimer

Licensed under **[GPL-3.0-or-later](LICENSE)**.

Not affiliated with, endorsed by, or supported by Stellantis, PSA, Peugeot, Citroën, DS Automobiles, Opel, Vauxhall, Continental, Google, or Apple. No firmware, keys, certificates, or proprietary assets are redistributed. Use at your own risk — this emulator is not validated for on-car use (`vehicle_tested=false`, `installable=false`).
