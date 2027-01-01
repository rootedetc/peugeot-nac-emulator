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

The packagers build the selected native launcher themselves (GUI binary +
`psa-nac-prepare-assets` helper) with `cargo build --release`, then bundle
those binaries. Choose the launcher with `NAC_LAUNCHER`:

- `NAC_LAUNCHER=rune` (default) — builds `launcher-rune/` (the Rune rewrite)
  and installs its `launcher-rune` binary inside the package as
  `psa-nac-launcher`.
- `NAC_LAUNCHER=gpui` — builds `launcher-rs/` (the original GPUI launcher),
  kept as a fallback while the Rune port reaches parity.

Either way the artifact contract is identical: the package contains
`psa-nac-launcher` + `psa-nac-prepare-assets`, and the wrappers export
`NAC_REPO_ROOT` / `NAC_PREPARE_BIN` / `NAC_QEMU_BIN` exactly as before.
To package a prebuilt QEMU instead, point `QEMU_DIR` at an extracted release
tarball (or set `ALLOW_MISSING_QEMU=1` for a dry run without QEMU):

```sh
# Rune launcher (default):
QEMU_DIR="$PWD/nac-qemu-native" sh packaging/macos/build_dmg.sh

# GPUI launcher (fallback):
NAC_LAUNCHER=gpui QEMU_DIR="$PWD/nac-qemu-native" sh packaging/macos/build_dmg.sh
```

If you prefer to build the binaries yourself, pass `LAUNCHER_BIN` and
`PREPARE_BIN` (or set `NAC_LAUNCHER_BUILD=0` after building the selected
crate) and the packagers skip their build step:

```sh
cargo build --release --manifest-path launcher-rune/Cargo.toml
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

- `NAC_LAUNCHER`: `rune` (default) or `gpui` — which launcher crate the
  packagers build and bundle (see above)
- `NAC_LAUNCHER_BUILD`: `0` skips the packagers' cargo build step (default
  `1`; also skipped automatically when `LAUNCHER_BIN` and `PREPARE_BIN`
  are both set)
- `NAC_LAUNCHER_OFFLINE`: `1` passes `--offline` to cargo (default `0`;
  requires a warm cargo cache)
- `QEMU_DIR`: directory containing patched `qemu-system-arm` (default: `<repo>/nac-qemu-native`)
- `LAUNCHER_BIN`: optional path to a prebuilt native launcher binary
  (auto-detected from `$QEMU_DIR/psa-nac-launcher` or
  `<crate>/target/release/<gui-bin>` for the selected `NAC_LAUNCHER`)
- `PREPARE_BIN`: path to `psa-nac-prepare-assets` (auto-detected from
  `$QEMU_DIR` or `<crate>/target/release`; packaging fails if neither is
  available)
- `OUT_DIR`: output directory (default: `<repo>/dist`)
- `APPIMAGETOOL`: path to `appimagetool` binary (Linux only)
- `APP_VERSION`: bundle version string for `Info.plist` (macOS only; defaults to `git describe --tags --always`)

## CI Requirements (`.github/workflows/release.yml`)

- The workflow sets `NAC_LAUNCHER` (default `rune`) at the top; flip it to
  `gpui` to ship the GPUI launcher instead. The build step runs
  `cargo fetch --locked` + `cargo build --release --locked` for the selected
  crate, and the packagers run with `NAC_LAUNCHER_BUILD=0`.
- **Network:** the Rune crate pins its UI framework to a git rev
  (`launcher-rune/Cargo.toml`). Ephemeral CI runners have an empty cargo
  cache, so the `cargo fetch` step needs network on every run; the build
  itself then works offline-from-cache. `Cargo.toml` and `Cargo.lock` must
  be committed in sync — `--locked` fails the build otherwise.
- **Linux hosts required for AppImage:** `packaging/linux/build_appimage.sh`
  cannot run on macOS; the release matrix builds it on `ubuntu-24.04`
  (x86_64) and `ubuntu-24.04-arm` (aarch64). Note the Rune crate has only
  been built on macOS so far — the Linux legs of the matrix are the first
  Linux build of `launcher-rune` and may need additional system packages.
- The macOS leg runs on `macos-latest` and must remain an arm64 runner for
  the `PSA-NAC-Emulator-macos-arm64.dmg` artifact name to stay truthful.
