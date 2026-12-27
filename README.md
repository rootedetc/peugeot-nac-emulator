# Peugeot NAC Full-OS Emulator

A native full-OS emulator for the **Peugeot / PSA NAC Wave 4** infotainment unit. It boots the real, unmodified ARM Linux kernel, `systemd`, Wayland compositor, and Qt5 apps on a patched **QEMU 11.1.4 i.MX6** model.

- **macOS & Linux:** opens a native **Cocoa** window on macOS and an **SDL2** window on Linux.
- **Read-only firmware:** the firmware image is never modified (`snapshot=on` only). All shims and stand-ins live in temporary RAM overlays.
- **Real pixels:** everything on screen is rendered by the actual head-unit software.

No firmware, keys, or proprietary assets are included in this repository.

## Screenshots

Unmodified 1920×720 frames captured directly from the running emulator:

![Six-tile HOME carousel](docs/img/home-carousel.png)
*HOME carousel with the shipped sidebar artwork.*

![Climate control UI](docs/img/climate.png)
*Climate control screen.*

![Settings and user profiles](docs/img/settings.png)
*Settings and user profile screen.*

## What currently works

- 100% hardware-offloaded 2D graphics (`nac-gal2d` on the patched QEMU i.MX6 model).
- ~5 minute cold boot on Apple Silicon TCG, and ~4 second resume from a saved snapshot (`savevm` / `loadvm`).
- All 7 shipped apps have rendered real pixels: FM Radio, Climate, Vehicle/Drive, Phone, Applications, Settings, and Navigation.
- FM Radio live UI and tuning (presets, list, frequency tuning).
- USB MP3 indexing when you pass `--usb-mp3`.
- Bluetooth, Wi-Fi, CarPlay, and Navigation D-Bus services start and own their names cleanly.
- 11-key quick-button window for triggering physical head-unit buttons like `HOME`.

## What doesn't work yet

- Occasional black-centre app surface race when opening an app.
- Opening all 6 apps cleanly in a single boot is not reliable yet.
- Phone UI still shows as disconnected even though the mock device list is populated.
- Live audio sink routing and the interactive Radio/USB walkthrough are incomplete.
- Navigation map tiles are blocked on the owner's `PSA.NKS` decryption key (the placeholder file in firmware is not a map).
- Apple CarPlay tile stays dim without a plugged-in device.
- Live Linux SDL2 re-verification is still pending.
- Not tested on a real car (`vehicle_tested=false`, `installable=false`).

## How to run it

### Prerequisites

You need your own Peugeot / PSA NAC Wave 4 firmware dump placed locally (no firmware is included in this repo):

- **Firmware & assets:** `firmware/w4-44.07.33.32` and staged assets under `emulator-rt/guest`, plus the pinned Zig toolchain under `tools/zig`, `dtc`, `cpio`, and QEMU build dependencies.
- **macOS:** `brew install e2fsprogs` (for `mkfs.ext4` and `debugfs`).
- **Linux:** `e2fsprogs`, `libsdl2-dev`, and `libpulse-dev` with a running PulseAudio or PipeWire-pulse session (for `--audio-live`).

Check your setup at any time with:

```sh
python3 tools/check_assets.py --doctor
sh tools/check_host.sh
```

`tools/check_host.sh` runs the offline test suite without booting QEMU.

### Download desktop app & patched QEMU 11.1.4

**Desktop launcher app (recommended):**

- [macOS Apple Silicon (`.dmg`)](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-macos-arm64.dmg) — drag **PSA NAC Emulator.app** into Applications
- [Linux x86_64 (`.AppImage`)](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-linux-x86_64.AppImage) — `chmod +x` and run
- [Linux aarch64 (`.AppImage`)](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/PSA-NAC-Emulator-linux-aarch64.AppImage) — `chmod +x` and run

**Raw patched QEMU 11.1.4 archives:**

- [macOS Apple Silicon](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/nac-qemu-macos-arm64.tar.gz)
- [Linux x86_64](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/nac-qemu-linux-x86_64.tar.gz)
- [Linux aarch64](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/nac-qemu-linux-aarch64.tar.gz)
- [SHA-256 checksums](https://github.com/rootedetc/psa-nac-emulation/releases/latest/download/SHA256SUMS.txt)

Extract the archive into your home directory: `tar -xzf nac-qemu-<platform>.tar.gz -C "$HOME"`. This installs the binary and matching plugin header in `~/nac-qemu-native`. On macOS, install the runtime libraries with `brew install glib pixman`; on Ubuntu 24.04, use `sudo apt install libglib2.0-0t64 libpixman-1-0 libsdl2-2.0-0 libpulse0`. The archive lists the libraries linked on the build runner in `runtime-libraries.txt`; other systems or Homebrew versions may need additional compatible libraries. Linux builds require a compatible glibc (Ubuntu 24.04 or newer). You still need your own firmware and the other prerequisites above.

### Build patched QEMU 11.1.4

Clone QEMU at tag `v11.1.4`, apply our patches, and build it:

```sh
export QEMU_SRC=/tmp/nac-native-11.1.4
sh tools/build_qemu_native.sh
```

This builds `$HOME/nac-qemu-native/qemu-system-arm`.

### Boot the emulator

Always launch QEMU through `tools/qemu_gate.sh`:

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full
```

Optional flags:

- `--scale 2` — fit the 1920×720 panel to your screen (zoom-to-fit on macOS, fullscreen on Linux).
- `--audio-live` — enable host audio output.
- `--usb-mp3 ./music` — mount a local folder of MP3 files as a USB stick.
- `--nav-map ./owner-map.img` — attach your own read-only Navigation map image.
- `--headless` — run with the serial console only (no window).
- `--help` — list all launch options.

### Instant resume with snapshots

Boot once with `--savevm` pointing to a private scratch directory:

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full --savevm /tmp/nac-snap
```

Once the HOME screen is ready, save the snapshot:

```sh
python3 tools/native_snapshot.py save /tmp/nac-snap/qmp
```

Next time, resume in ~4 seconds using the same flags and media paths:

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full --loadvm /tmp/nac-snap
```

### Quick-button window

The launcher prints `NAC_VUC_HOME path=...` and `NAC_VUC_INJECT path=...`. Open the 11-key button bar in a second terminal:

```sh
# macOS (system Python includes Tk)
/usr/bin/python3 tools/nac_quick_buttons.py --home-counter <path> --queue <inject-path>

# Linux (install python3-tk)
python3 tools/nac_quick_buttons.py --home-counter <path> --queue <inject-path>
```

You can also trigger `HOME` directly from the CLI:

```sh
python3 tools/native_vuc_rtp.py --home-counter <path> home
```

## License & Disclaimer

Licensed under **GPL-3.0-or-later**. See [LICENSE](LICENSE) for details.

This project is not affiliated with, endorsed by, or supported by Stellantis, PSA, Peugeot, Citroën, DS Automobiles, Opel, Continental, Google, or Apple. No firmware, proprietary assets, keys, or certificates are redistributed.
