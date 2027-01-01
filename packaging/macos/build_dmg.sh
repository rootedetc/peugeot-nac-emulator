#!/bin/sh
# Build PSA NAC Emulator.app and package it into a macOS .dmg.
# SPDX-License-Identifier: GPL-3.0-or-later

set -eu

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
REPO_ROOT="${REPO_ROOT:-$(CDPATH= cd -- "$SCRIPT_DIR/../.." && pwd)}"
QEMU_DIR="${QEMU_DIR:-$REPO_ROOT/nac-qemu-native}"
OUT_DIR="${OUT_DIR:-$REPO_ROOT/dist}"
DMG_NAME="${DMG_NAME:-PSA-NAC-Emulator-macos-arm64.dmg}"
APP_NAME="PSA NAC Emulator"
BUNDLE_ID="com.rootedetc.psa-nac-emulator"

# Native Rune launcher (launcher-rune/). Installed inside the package as
# psa-nac-launcher alongside the psa-nac-prepare-assets helper.
LAUNCHER_CRATE_DIR="$REPO_ROOT/launcher-rune"
LAUNCHER_GUI_BIN="launcher-rune"

if [ -z "${APP_VERSION:-}" ]; then
    if command -v git >/dev/null 2>&1 && git -C "$REPO_ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        APP_VERSION="$(git -C "$REPO_ROOT" describe --tags --always 2>/dev/null | sed 's/^v//')"
    else
        APP_VERSION="0.1.0"
    fi
fi

if [ ! -x "$QEMU_DIR/qemu-system-arm" ] && [ "${ALLOW_MISSING_QEMU:-0}" != "1" ]; then
    printf 'Error: patched qemu-system-arm not found at %s/qemu-system-arm\n' "$QEMU_DIR" >&2
    printf 'Build it first with: sh tools/build_qemu_native.sh\n' >&2
    printf 'Or set QEMU_DIR=/path/to/nac-qemu-native (or ALLOW_MISSING_QEMU=1 for dry runs).\n' >&2
    exit 1
fi

# ALLOW_MISSING_QEMU=1 dry runs keep the exact DMG filename CI expects, so
# stamp the bundle itself and warn loudly: this is not a release artifact.
NO_QEMU_BUILD=0
if [ ! -x "$QEMU_DIR/qemu-system-arm" ]; then
    NO_QEMU_BUILD=1
    printf 'WARNING: ALLOW_MISSING_QEMU=1: building WITHOUT the patched qemu-system-arm.\n' >&2
    printf 'WARNING: the resulting %s is a dry-run artifact, NOT a release build; it cannot boot the NAC.\n' "$DMG_NAME" >&2
fi

WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/psa-nac-dmg.XXXXXX")"
trap 'rm -rf "$WORK_DIR"' EXIT

STAGE_DIR="$WORK_DIR/stage"
APP_BUNDLE="$STAGE_DIR/$APP_NAME.app"
APP_CONTENTS="$APP_BUNDLE/Contents"
APP_MACOS="$APP_CONTENTS/MacOS"
APP_RESOURCES="$APP_CONTENTS/Resources"
APP_REPO_DIR="$APP_RESOURCES/app"
APP_QEMU_DIR="$APP_RESOURCES/qemu"

mkdir -p "$APP_MACOS" "$APP_REPO_DIR" "$APP_QEMU_DIR" "$OUT_DIR"

# Copy core repository scripts and patches (excluding local/proprietary artifacts).
copy_repo_tree() {
    for f in run-native-qemu.sh requirements.txt LICENSE; do
        if [ -f "$REPO_ROOT/$f" ]; then
            cp "$REPO_ROOT/$f" "$APP_REPO_DIR/$f"
        fi
    done
    chmod +x "$APP_REPO_DIR/run-native-qemu.sh" 2>/dev/null || true

    if [ -d "$REPO_ROOT/tools" ]; then
        mkdir -p "$APP_REPO_DIR/tools"
        (cd "$REPO_ROOT/tools" && tar \
            --exclude='__pycache__' \
            --exclude='*.pyc' \
            --exclude='*.tar.gz' \
            --exclude='ghidra' \
            --exclude='jdk*' \
            --exclude='zig*' \
            --exclude='fakehome' \
            -cf - .) | (cd "$APP_REPO_DIR/tools" && tar -xf -)
    fi

    if [ -d "$REPO_ROOT/cockpit" ]; then
        mkdir -p "$APP_REPO_DIR/cockpit"
        (cd "$REPO_ROOT/cockpit" && tar --exclude='__pycache__' --exclude='*.pyc' -cf - .) | \
            (cd "$APP_REPO_DIR/cockpit" && tar -xf -)
    fi

    if [ -d "$REPO_ROOT/emulator-rt" ]; then
        mkdir -p "$APP_REPO_DIR/emulator-rt"
        (cd "$REPO_ROOT/emulator-rt" && tar \
            --exclude='__pycache__' \
            --exclude='*.pyc' \
            --exclude='build' \
            --exclude='images' \
            --exclude='debs' \
            --exclude='guest/assets' \
            --exclude='guest/mesa' \
            --exclude='*.o' \
            --exclude='*.so' \
            --exclude='*.so.*' \
            -cf - .) | (cd "$APP_REPO_DIR/emulator-rt" && tar -xf -)
    fi

    # Bundle the local ubi_reader checkout (GPL-3.0; its LICENSE travels with
    # the tree) when present. CI checkouts without it must not fail.
    if [ -d "$REPO_ROOT/repos/ubi_reader" ]; then
        mkdir -p "$APP_REPO_DIR/repos/ubi_reader"
        (cd "$REPO_ROOT/repos/ubi_reader" && tar \
            --exclude='__pycache__' \
            --exclude='*.pyc' \
            -cf - .) | (cd "$APP_REPO_DIR/repos/ubi_reader" && tar -xf -)
    fi
}

copy_repo_tree

# Stamp ALLOW_MISSING_QEMU=1 dry runs inside the bundle: the exact DMG
# filename stays intact for CI, but the app itself carries the no-QEMU marker.
if [ "$NO_QEMU_BUILD" = 1 ]; then
    cat > "$APP_RESOURCES/BUILD-NOTE-NO-QEMU.txt" <<'EOF'
This build was produced with ALLOW_MISSING_QEMU=1 and does NOT contain the
patched qemu-system-arm binary. It is a packaging dry run, not a release
artifact: the emulator cannot boot the NAC without the patched QEMU.
Build it with: sh tools/build_qemu_native.sh (or set QEMU_DIR), then repackage.
EOF
fi

# Build the selected native launcher (GUI binary + psa-nac-prepare-assets
# helper) unless the caller prebuilt it (NAC_LAUNCHER_BUILD=0) or passed
# explicit LAUNCHER_BIN/PREPARE_BIN paths. The Rune crate pins its UI
# framework to a git rev; `cargo fetch --locked` populates the cargo cache
# up front so the build itself runs offline-from-cache (set
# NAC_LAUNCHER_OFFLINE=1 to force --offline; first fetch needs network).
if [ "${NAC_LAUNCHER_BUILD:-1}" = "1" ] && [ -z "${LAUNCHER_BIN:-}" ] && [ -z "${PREPARE_BIN:-}" ]; then
    if [ "${NAC_LAUNCHER_OFFLINE:-0}" = "1" ]; then
        cargo build --release --locked --offline --manifest-path "$LAUNCHER_CRATE_DIR/Cargo.toml"
    else
        cargo fetch --locked --manifest-path "$LAUNCHER_CRATE_DIR/Cargo.toml"
        cargo build --release --locked --manifest-path "$LAUNCHER_CRATE_DIR/Cargo.toml"
    fi
fi

# Bundle the selected native launcher binary if present (installed inside
# the package as psa-nac-launcher regardless of its crate binary name).
NATIVE_LAUNCHER_SRC=""
if [ -n "${LAUNCHER_BIN:-}" ] && [ -x "$LAUNCHER_BIN" ]; then
    NATIVE_LAUNCHER_SRC="$LAUNCHER_BIN"
elif [ -x "$QEMU_DIR/psa-nac-launcher" ]; then
    NATIVE_LAUNCHER_SRC="$QEMU_DIR/psa-nac-launcher"
elif [ -x "$LAUNCHER_CRATE_DIR/target/release/$LAUNCHER_GUI_BIN" ]; then
    NATIVE_LAUNCHER_SRC="$LAUNCHER_CRATE_DIR/target/release/$LAUNCHER_GUI_BIN"
fi
if [ -n "$NATIVE_LAUNCHER_SRC" ]; then
    cp "$NATIVE_LAUNCHER_SRC" "$APP_MACOS/psa-nac-launcher"
    chmod +x "$APP_MACOS/psa-nac-launcher"
fi

# Bundle the asset preparation helper for the native and Python launchers.
NATIVE_PREPARE_SRC=""
if [ -n "${PREPARE_BIN:-}" ] && [ -x "$PREPARE_BIN" ]; then
    NATIVE_PREPARE_SRC="$PREPARE_BIN"
elif [ -x "$QEMU_DIR/psa-nac-prepare-assets" ]; then
    NATIVE_PREPARE_SRC="$QEMU_DIR/psa-nac-prepare-assets"
elif [ -x "$LAUNCHER_CRATE_DIR/target/release/psa-nac-prepare-assets" ]; then
    NATIVE_PREPARE_SRC="$LAUNCHER_CRATE_DIR/target/release/psa-nac-prepare-assets"
fi
if [ -z "$NATIVE_PREPARE_SRC" ]; then
    echo "error: psa-nac-prepare-assets not found; build it with:" >&2
    echo "  cargo build --release --manifest-path $LAUNCHER_CRATE_DIR/Cargo.toml --bin psa-nac-prepare-assets" >&2
    echo "or set PREPARE_BIN to its path." >&2
    exit 1
fi
cp "$NATIVE_PREPARE_SRC" "$APP_MACOS/psa-nac-prepare-assets"
chmod +x "$APP_MACOS/psa-nac-prepare-assets"

# Fail packaging if the runtime lacks any patch used by the build.
source_id="$(python3 "$REPO_ROOT/tools/qemu_manifest.py")"
bundle_id="$(python3 "$APP_REPO_DIR/tools/qemu_manifest.py")"
[ -n "$source_id" ] && [ "$source_id" = "$bundle_id" ] || exit 1

# Bundle patched QEMU binary and accompanying license/share files.
if [ -x "$QEMU_DIR/qemu-system-arm" ]; then
    cp "$QEMU_DIR/qemu-system-arm" "$APP_QEMU_DIR/qemu-system-arm"
    chmod +x "$APP_QEMU_DIR/qemu-system-arm"
    if [ -f "$QEMU_DIR/.nac-patches-sha256" ]; then
        cp "$QEMU_DIR/.nac-patches-sha256" "$APP_QEMU_DIR/"
    fi
    for extra in PROJECT-LICENSE.txt QEMU-COPYING.txt runtime-libraries.txt; do
        if [ -f "$QEMU_DIR/$extra" ]; then
            cp "$QEMU_DIR/$extra" "$APP_QEMU_DIR/$extra"
        fi
    done
    if [ -d "$QEMU_DIR/share" ]; then
        cp -R "$QEMU_DIR/share" "$APP_QEMU_DIR/share"
    fi
fi

# Bundle app icon if present.
if [ -f "$REPO_ROOT/packaging/assets/AppIcon.icns" ]; then
    cp "$REPO_ROOT/packaging/assets/AppIcon.icns" "$APP_RESOURCES/AppIcon.icns"
fi

# Generate Contents/Info.plist
cat > "$APP_CONTENTS/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>$APP_NAME</string>
    <key>CFBundleDisplayName</key>
    <string>$APP_NAME</string>
    <key>CFBundleIdentifier</key>
    <string>$BUNDLE_ID</string>
    <key>CFBundleVersion</key>
    <string>$APP_VERSION</string>
    <key>CFBundleShortVersionString</key>
    <string>$APP_VERSION</string>
    <key>CFBundleExecutable</key>
    <string>psa-nac-emulator</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>LSMinimumSystemVersion</key>
    <string>13.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
EOF

# Generate Contents/MacOS/psa-nac-emulator launcher wrapper
cat > "$APP_MACOS/psa-nac-emulator" <<'EOF'
#!/bin/sh
# Launcher wrapper for PSA NAC Emulator.app
# SPDX-License-Identifier: GPL-3.0-or-later

set -eu

MACOS_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
APP_RESOURCES="$(CDPATH= cd -- "$MACOS_DIR/../Resources" && pwd)"
APP_DIR="$APP_RESOURCES/app"
QEMU_DIR="$APP_RESOURCES/qemu"
NATIVE_LAUNCHER="$MACOS_DIR/psa-nac-launcher"
LOG_FILE="$HOME/Library/Logs/PSA-NAC-Emulator.log"
VENV_DIR="$HOME/Library/Application Support/psa-nac-emulator/venv"
VENV_PY="$VENV_DIR/bin/python3"

mkdir -p "$(dirname -- "$LOG_FILE")" 2>/dev/null || true
log() {
    printf '[%s] %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ' 2>/dev/null || printf 'now')" "$*" >>"$LOG_FILE" 2>/dev/null || true
}

if [ ! -t 2 ]; then
    exec 2>>"$LOG_FILE"
fi

log "Starting PSA NAC Emulator wrapper"

export PATH="/opt/homebrew/bin:/usr/local/bin:$QEMU_DIR:$PATH"
export NAC_REPO_ROOT="$APP_DIR"
export NAC_PREPARE_BIN="$MACOS_DIR/psa-nac-prepare-assets"
if [ -x "$QEMU_DIR/qemu-system-arm" ]; then
    export NAC_QEMU_BIN="$QEMU_DIR/qemu-system-arm"
fi
export PYTHONPATH="$APP_DIR${PYTHONPATH:+:$PYTHONPATH}"

# Bundled native Rust launcher (zero Python dependency).
if [ -x "$NATIVE_LAUNCHER" ]; then
    log "Launching native binary: $NATIVE_LAUNCHER"
    exec "$NATIVE_LAUNCHER" "$@"
fi

MSG="Bundled native launcher not found at:
  $NATIVE_LAUNCHER

You can also run the CLI script directly from Terminal:
  \"$APP_DIR/run-native-qemu.sh\" --help

Log: $LOG_FILE"

log "Native launcher missing; falling back to CLI instructions"
printf '%s\n\n' "$MSG" >&2
if [ -x "$APP_DIR/run-native-qemu.sh" ]; then
    exec "$APP_DIR/run-native-qemu.sh" --help
fi
exit 1
EOF
chmod +x "$APP_MACOS/psa-nac-emulator"

DMG_PATH="$OUT_DIR/$DMG_NAME"
rm -f "$DMG_PATH"

if command -v create-dmg >/dev/null 2>&1; then
    BG_ARGS=""
    VOL_ICON_ARGS=""
    if [ -f "$REPO_ROOT/packaging/assets/dmg-background.png" ]; then
        set -- --background "$REPO_ROOT/packaging/assets/dmg-background.png"
    else
        set --
    fi
    if [ -f "$REPO_ROOT/packaging/assets/AppIcon.icns" ]; then
        set -- "$@" --volicon "$REPO_ROOT/packaging/assets/AppIcon.icns"
    fi
    create-dmg \
        --volname "$APP_NAME" \
        "$@" \
        --window-pos 200 120 \
        --window-size 660 400 \
        --icon-size 128 \
        --icon "$APP_NAME.app" 175 190 \
        --hide-extension "$APP_NAME.app" \
        --app-drop-link 485 190 \
        --no-internet-enable \
        "$DMG_PATH" \
        "$APP_BUNDLE"
else
    # Add /Applications symlink for standard drag-to-install DMG layout.
    ln -s /Applications "$STAGE_DIR/Applications"
    if ! command -v hdiutil >/dev/null 2>&1; then
        printf 'Error: hdiutil is required to build a macOS .dmg.\n' >&2
        exit 1
    fi
    hdiutil create \
        -volname "$APP_NAME" \
        -srcfolder "$STAGE_DIR" \
        -ov \
        -format UDZO \
        "$DMG_PATH"
fi

printf 'Built %s\n' "$DMG_PATH"
if [ "$NO_QEMU_BUILD" = 1 ]; then
    printf 'WARNING: %s was built WITHOUT QEMU (ALLOW_MISSING_QEMU=1), dry-run artifact, not for release. See BUILD-NOTE-NO-QEMU.txt inside the app.\n' "$DMG_PATH" >&2
fi
