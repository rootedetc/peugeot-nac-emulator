# Packaging

Scripts for building desktop packages (`.dmg` on macOS, `.AppImage` on Linux) that bundle the repository scripts, `tools/patches/`, the native launcher and asset-preparation helper, and the patched `qemu-system-arm` binary.

No firmware, keys, or proprietary assets are bundled. The guided **Prepare…** flow supports both authorized prepared/extracted folders and the **online pipeline** (`Download && prepare from official update`), which downloads the official public Wave 4 update tar, decrypts it with the public community key, unpacks the UBIFS rootfs, and prepares all boot assets. See [docs/DUMP.md](../docs/DUMP.md) for the full guide.

## Runtime Prerequisites

The app wrapper resolves a launcher in the following priority order:

1. **Bundled native Rust launcher (`psa-nac-launcher`)** — launched immediately with zero Python dependency if bundled in `Contents/MacOS/psa-nac-launcher` (macOS) or `usr/bin/psa-nac-launcher` (Linux).
2. **Python 3 with `PySide6`** — checks system Python candidates and a dedicated venv (`$HOME/Library/Application Support/psa-nac-emulator/venv` on macOS, `$HOME/.local/share/psa-nac-emulator/venv` on Linux).
3. **Auto-install prompt (non-TTY)** — if `PySide6` is missing when double-clicked, offers to create the dedicated venv, install `PySide6` via `pip`, and launch automatically. On a TTY, prints install instructions and falls back to `run-native-qemu.sh --help`.

Both packages also ship `psa-nac-prepare-assets` beside the native launcher. The app wrappers export its path as `NAC_PREPARE_BIN` for the Python fallback and guided setup.

Startup diagnostics and stderr are logged to:
- macOS: `~/Library/Logs/PSA-NAC-Emulator.log`
- Linux: `${XDG_STATE_HOME:-~/.local/state}/psa-nac-emulator/launcher.log`

- **QEMU runtime libraries** on the host:
  - macOS: `brew install glib pixman`
  - Debian/Ubuntu: `libglib2.0-0`, `libpixman-1-0`, `libsdl2-2.0-0`, `libpulse0`

## Building Locally

Build both native binaries and the patched `qemu-system-arm` (or point `QEMU_DIR` at an extracted release tarball and set `LAUNCHER_BIN`/`PREPARE_BIN`):

```sh
cargo build --release --manifest-path launcher-rs/Cargo.toml
QEMU_DEST="$PWD/nac-qemu-native" sh tools/build_qemu_native.sh
```

### macOS `.dmg`

```sh
QEMU_DIR="$PWD/nac-qemu-native" sh packaging/macos/build_dmg.sh
```

Output: `dist/PSA-NAC-Emulator-macos-arm64.dmg` (contains `PSA NAC Emulator.app` and an `/Applications` symlink).

### Linux `.AppImage`

Requires `appimagetool` in `PATH` or via `APPIMAGETOOL=/path/to/appimagetool`:

```sh
QEMU_DIR="$PWD/nac-qemu-native" sh packaging/linux/build_appimage.sh
```

Output: `dist/PSA-NAC-Emulator-linux-<arch>.AppImage` (`x86_64` or `aarch64`).

### Environment Variables

- `QEMU_DIR`: directory containing patched `qemu-system-arm` (default: `<repo>/nac-qemu-native`)
- `LAUNCHER_BIN`: optional path to a prebuilt native `psa-nac-launcher` binary (auto-detected from `$QEMU_DIR/psa-nac-launcher` or `launcher-rs/target/release/psa-nac-launcher`)
- `PREPARE_BIN`: path to `psa-nac-prepare-assets` (auto-detected from `$QEMU_DIR` or `launcher-rs/target/release`; packaging fails if neither is available)
- `OUT_DIR`: output directory (default: `<repo>/dist`)
- `APPIMAGETOOL`: path to `appimagetool` binary (Linux only)
- `APP_VERSION`: bundle version string for `Info.plist` (macOS only; defaults to `git describe --tags --always`)
