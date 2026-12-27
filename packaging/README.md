# Packaging

Scripts for building desktop packages (`.dmg` on macOS, `.AppImage` on Linux) that bundle the repository scripts, `tools/patches/`, and the patched `qemu-system-arm` binary.

No firmware or proprietary assets are bundled. You must supply your own NAC firmware dump at runtime.

## Runtime Prerequisites

The app wrapper resolves a launcher in the following priority order:

1. **Bundled native Rust launcher (`psa-nac-launcher`)** — launched immediately with zero Python dependency if bundled in `Contents/MacOS/psa-nac-launcher` (macOS) or `usr/bin/psa-nac-launcher` (Linux).
2. **Python 3 with `PySide6`** — checks system Python candidates and a dedicated venv (`$HOME/Library/Application Support/psa-nac-emulator/venv` on macOS, `$HOME/.local/share/psa-nac-emulator/venv` on Linux).
3. **Auto-install prompt (non-TTY)** — if `PySide6` is missing when double-clicked, offers to create the dedicated venv, install `PySide6` via `pip`, and launch automatically. On a TTY, prints install instructions and falls back to `run-native-qemu.sh --help`.

Startup diagnostics and stderr are logged to:
- macOS: `~/Library/Logs/PSA-NAC-Emulator.log`
- Linux: `${XDG_STATE_HOME:-~/.local/state}/psa-nac-emulator/launcher.log`

- **QEMU runtime libraries** on the host:
  - macOS: `brew install glib pixman`
  - Debian/Ubuntu: `libglib2.0-0`, `libpixman-1-0`, `libsdl2-2.0-0`, `libpulse0`

## Building Locally

First build the patched `qemu-system-arm` binary (or point `QEMU_DIR` at an extracted release tarball):

```sh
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
- `OUT_DIR`: output directory (default: `<repo>/dist`)
- `APPIMAGETOOL`: path to `appimagetool` binary (Linux only)
- `APP_VERSION`: bundle version string for `Info.plist` (macOS only; defaults to `git describe --tags --always`)
