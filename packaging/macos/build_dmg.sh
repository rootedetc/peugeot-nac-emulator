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

# Native launcher selection. NAC_LAUNCHER=rune (default) packages the Rune
# launcher built from launcher-rune/; NAC_LAUNCHER=gpui keeps the GPUI
# launcher from launcher-rs/. Either way the bundled GUI binary is installed
# as psa-nac-launcher and the helper as psa-nac-prepare-assets, so the
# artifact contract is identical.
NAC_LAUNCHER="${NAC_LAUNCHER:-rune}"
case "$NAC_LAUNCHER" in
    rune)
        LAUNCHER_CRATE_DIR="$REPO_ROOT/launcher-rune"
        LAUNCHER_GUI_BIN="launcher-rune"
        ;;
    gpui)
        LAUNCHER_CRATE_DIR="$REPO_ROOT/launcher-rs"
        LAUNCHER_GUI_BIN="psa-nac-launcher"
        ;;
    *)
        printf 'Error: NAC_LAUNCHER must be "rune" or "gpui" (got "%s").\n' "$NAC_LAUNCHER" >&2
        exit 1
        ;;
esac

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

    if [ -d "$REPO_ROOT/launcher" ]; then
        mkdir -p "$APP_REPO_DIR/launcher"
        (cd "$REPO_ROOT/launcher" && tar --exclude='__pycache__' --exclude='*.pyc' -cf - .) | \
            (cd "$APP_REPO_DIR/launcher" && tar -xf -)
    fi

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

# Priority 1: Bundled native Rust launcher (zero Python dependency).
if [ -x "$NATIVE_LAUNCHER" ]; then
    log "Launching native binary: $NATIVE_LAUNCHER"
    exec "$NATIVE_LAUNCHER" "$@"
fi

# Helper: find a Python interpreter that can import PySide6.
find_pyside6_python() {
    for candidate in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 "$VENV_PY"; do
        PY_PATH=""
        case "$candidate" in
            /*)
                if [ -x "$candidate" ]; then
                    PY_PATH="$candidate"
                fi
                ;;
            *)
                if command -v "$candidate" >/dev/null 2>&1; then
                    PY_PATH="$(command -v "$candidate")"
                fi
                ;;
        esac
        if [ -n "$PY_PATH" ] && "$PY_PATH" -c "import PySide6" >/dev/null 2>&1; then
            printf '%s\n' "$PY_PATH"
            return 0
        fi
    done
    return 1
}

# Helper: find any usable Python 3 interpreter (for creating the venv).
find_base_python() {
    for candidate in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
        case "$candidate" in
            /*)
                if [ -x "$candidate" ]; then
                    printf '%s\n' "$candidate"
                    return 0
                fi
                ;;
            *)
                if command -v "$candidate" >/dev/null 2>&1; then
                    command -v "$candidate"
                    return 0
                fi
                ;;
        esac
    done
    return 1
}

show_error_dialog() {
    osascript - "$1" <<'APPLESCRIPT' >/dev/null 2>&1 || true
on run argv
    display dialog (item 1 of argv) with title "PSA NAC Emulator" buttons {"OK"} default button "OK" with icon caution
end run
APPLESCRIPT
}

# Priority 2: System Python or dedicated venv with PySide6.
if [ -f "$APP_DIR/launcher/main.py" ]; then
    PYTHON_BIN="$(find_pyside6_python || true)"
    if [ -n "$PYTHON_BIN" ]; then
        log "Launching Python GUI with: $PYTHON_BIN"
        cd "$APP_DIR"
        exec "$PYTHON_BIN" -m launcher.main "$@"
    fi
fi

# Priority 3: Auto-install prompt when PySide6 is missing and no TTY.
if [ ! -t 1 ] && command -v osascript >/dev/null 2>&1 && [ -f "$APP_DIR/launcher/main.py" ]; then
    BASE_PYTHON="$(find_base_python || true)"
    if [ -z "$BASE_PYTHON" ]; then
        ERR_MSG="PSA NAC Emulator requires Python 3 with PySide6 to open the graphical launcher, but python3 was not found.

Install Python 3 (e.g. via Homebrew: brew install python) and try again.

Log: $LOG_FILE"
        log "ERROR: python3 not found"
        show_error_dialog "$ERR_MSG"
        exit 1
    fi

    PROMPT_MSG="PSA NAC Emulator requires PySide6 to open the graphical launcher.

Install PySide6 into a dedicated virtual environment and launch now?

Location:
  $VENV_DIR

Log:
  $LOG_FILE"

    CHOICE="$(osascript - "$PROMPT_MSG" <<'APPLESCRIPT' 2>>"$LOG_FILE" || true
on run argv
    set choice to button returned of (display dialog (item 1 of argv) with title "PSA NAC Emulator" buttons {"Cancel", "Install PySide6 & Launch"} default button "Install PySide6 & Launch")
    return choice
end run
APPLESCRIPT
)"

    if [ "$CHOICE" = "Install PySide6 & Launch" ]; then
        log "User confirmed PySide6 venv install using $BASE_PYTHON -> $VENV_DIR"
        mkdir -p "$(dirname -- "$VENV_DIR")" >>"$LOG_FILE" 2>&1
        if "$BASE_PYTHON" -m venv "$VENV_DIR" >>"$LOG_FILE" 2>&1 && \
           "$VENV_PY" -m pip install PySide6 >>"$LOG_FILE" 2>&1 && \
           "$VENV_PY" -c "import PySide6" >/dev/null 2>&1; then
            log "PySide6 installed successfully; launching GUI"
            cd "$APP_DIR"
            exec "$VENV_PY" -m launcher.main "$@"
        else
            log "ERROR: Failed to install PySide6 into $VENV_DIR"
            FAIL_MSG="Failed to install PySide6 into:
  $VENV_DIR

See the log for details:
  $LOG_FILE"
            show_error_dialog "$FAIL_MSG"
            exit 1
        fi
    else
        log "User cancelled PySide6 installation"
        exit 1
    fi
fi

MSG="PSA NAC Emulator requires Python 3 with PySide6 to open the graphical launcher.

Install PySide6 with:
  pip3 install PySide6

You can also run the CLI script directly from Terminal:
  \"$APP_DIR/run-native-qemu.sh\" --help

Log: $LOG_FILE"

log "PySide6 not found; falling back to CLI instructions"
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
