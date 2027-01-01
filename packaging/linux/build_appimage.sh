#!/bin/sh
# Build PSA NAC Emulator AppDir and package it into a Linux AppImage.
# SPDX-License-Identifier: GPL-3.0-or-later

set -eu

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
REPO_ROOT="${REPO_ROOT:-$(CDPATH= cd -- "$SCRIPT_DIR/../.." && pwd)}"
QEMU_DIR="${QEMU_DIR:-$REPO_ROOT/nac-qemu-native}"
OUT_DIR="${OUT_DIR:-$REPO_ROOT/dist}"

HOST_ARCH="$(uname -m)"
case "$HOST_ARCH" in
    x86_64|amd64)
        ARCH="x86_64"
        ;;
    aarch64|arm64)
        ARCH="aarch64"
        ;;
    *)
        ARCH="$HOST_ARCH"
        ;;
esac

APPIMAGE_NAME="${APPIMAGE_NAME:-PSA-NAC-Emulator-linux-${ARCH}.AppImage}"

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

if [ ! -x "$QEMU_DIR/qemu-system-arm" ] && [ "${ALLOW_MISSING_QEMU:-0}" != "1" ]; then
    printf 'Error: patched qemu-system-arm not found at %s/qemu-system-arm\n' "$QEMU_DIR" >&2
    printf 'Build it first with: sh tools/build_qemu_native.sh\n' >&2
    printf 'Or set QEMU_DIR=/path/to/nac-qemu-native (or ALLOW_MISSING_QEMU=1 for dry runs).\n' >&2
    exit 1
fi

# ALLOW_MISSING_QEMU=1 dry runs keep the exact AppImage filename CI expects,
# so stamp the AppDir itself and warn loudly: this is not a release artifact.
NO_QEMU_BUILD=0
if [ ! -x "$QEMU_DIR/qemu-system-arm" ]; then
    NO_QEMU_BUILD=1
    printf 'WARNING: ALLOW_MISSING_QEMU=1: building WITHOUT the patched qemu-system-arm.\n' >&2
    printf 'WARNING: the resulting %s is a dry-run artifact, NOT a release build; it cannot boot the NAC.\n' "$APPIMAGE_NAME" >&2
fi

APPIMAGETOOL="${APPIMAGETOOL:-}"
if [ -z "$APPIMAGETOOL" ]; then
    if command -v appimagetool >/dev/null 2>&1; then
        APPIMAGETOOL="$(command -v appimagetool)"
    elif command -v appimagetool-"$ARCH".AppImage >/dev/null 2>&1; then
        APPIMAGETOOL="$(command -v appimagetool-"$ARCH".AppImage)"
    else
        printf 'Error: appimagetool not found in PATH.\n' >&2
        printf 'Install appimagetool or set APPIMAGETOOL=/path/to/appimagetool.\n' >&2
        exit 1
    fi
fi

WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/psa-nac-appimage.XXXXXX")"
trap 'rm -rf "$WORK_DIR"' EXIT

APPDIR="$WORK_DIR/PSA-NAC-Emulator.AppDir"
APP_SHARE="$APPDIR/usr/share/psa-nac-emulator"
APP_BIN="$APPDIR/usr/bin"
APP_LICENSES="$APPDIR/usr/share/licenses/psa-nac-emulator"
APP_ICONS="$APPDIR/usr/share/icons/hicolor/scalable/apps"
APP_DESKTOP_DIR="$APPDIR/usr/share/applications"

mkdir -p "$APP_SHARE" "$APP_BIN" "$APP_LICENSES" "$APP_ICONS" "$APP_DESKTOP_DIR" "$OUT_DIR"

# Copy core repository scripts and patches (excluding local/proprietary artifacts).
copy_repo_tree() {
    for f in run-native-qemu.sh requirements.txt LICENSE; do
        if [ -f "$REPO_ROOT/$f" ]; then
            cp "$REPO_ROOT/$f" "$APP_SHARE/$f"
        fi
    done
    chmod +x "$APP_SHARE/run-native-qemu.sh" 2>/dev/null || true

    if [ -d "$REPO_ROOT/launcher" ]; then
        mkdir -p "$APP_SHARE/launcher"
        (cd "$REPO_ROOT/launcher" && tar --exclude='__pycache__' --exclude='*.pyc' -cf - .) | \
            (cd "$APP_SHARE/launcher" && tar -xf -)
    fi

    if [ -d "$REPO_ROOT/tools" ]; then
        mkdir -p "$APP_SHARE/tools"
        (cd "$REPO_ROOT/tools" && tar \
            --exclude='__pycache__' \
            --exclude='*.pyc' \
            --exclude='*.tar.gz' \
            --exclude='ghidra' \
            --exclude='jdk*' \
            --exclude='zig*' \
            --exclude='fakehome' \
            -cf - .) | (cd "$APP_SHARE/tools" && tar -xf -)
    fi

    if [ -d "$REPO_ROOT/cockpit" ]; then
        mkdir -p "$APP_SHARE/cockpit"
        (cd "$REPO_ROOT/cockpit" && tar --exclude='__pycache__' --exclude='*.pyc' -cf - .) | \
            (cd "$APP_SHARE/cockpit" && tar -xf -)
    fi

    if [ -d "$REPO_ROOT/emulator-rt" ]; then
        mkdir -p "$APP_SHARE/emulator-rt"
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
            -cf - .) | (cd "$APP_SHARE/emulator-rt" && tar -xf -)
    fi

    # Bundle the local ubi_reader checkout (GPL-3.0; its LICENSE travels with
    # the tree) when present. CI checkouts without it must not fail.
    if [ -d "$REPO_ROOT/repos/ubi_reader" ]; then
        mkdir -p "$APP_SHARE/repos/ubi_reader"
        (cd "$REPO_ROOT/repos/ubi_reader" && tar \
            --exclude='__pycache__' \
            --exclude='*.pyc' \
            -cf - .) | (cd "$APP_SHARE/repos/ubi_reader" && tar -xf -)
    fi
}

copy_repo_tree

# Stamp ALLOW_MISSING_QEMU=1 dry runs inside the AppDir: the exact AppImage
# filename stays intact for CI, but the bundle itself carries the no-QEMU
# marker at its root (visible on the mounted AppImage).
if [ "$NO_QEMU_BUILD" = 1 ]; then
    cat > "$APPDIR/BUILD-NOTE-NO-QEMU.txt" <<'EOF'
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
    cp "$NATIVE_LAUNCHER_SRC" "$APP_BIN/psa-nac-launcher"
    chmod +x "$APP_BIN/psa-nac-launcher"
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
cp "$NATIVE_PREPARE_SRC" "$APP_BIN/psa-nac-prepare-assets"
chmod +x "$APP_BIN/psa-nac-prepare-assets"

# Fail packaging if the runtime lacks any patch used by the build.
source_id="$(python3 "$REPO_ROOT/tools/qemu_manifest.py")"
bundle_id="$(python3 "$APP_SHARE/tools/qemu_manifest.py")"
[ -n "$source_id" ] && [ "$source_id" = "$bundle_id" ] || exit 1

# Bundle patched QEMU binary and accompanying license/share files.
if [ -x "$QEMU_DIR/qemu-system-arm" ]; then
    # Refuse to bundle an executable that does not carry the exact patch and
    # binary manifest of this app; the launcher would otherwise reject it and
    # every user would be sent through a rebuild on first launch.
    stamp_expected="$WORK_DIR/qemu-stamp.expected"
    python3 "$REPO_ROOT/tools/qemu_manifest.py" "$QEMU_DIR/qemu-system-arm" > "$stamp_expected"
    if [ ! -f "$QEMU_DIR/.nac-patches-sha256" ] ||
       ! cmp -s "$QEMU_DIR/.nac-patches-sha256" "$stamp_expected"; then
        printf 'Error: %s/.nac-patches-sha256 is missing or does not match the QEMU binary and patch set.\n' "$QEMU_DIR" >&2
        printf 'Rebuild it with: QEMU_DEST=%s sh tools/build_qemu_native.sh\n' "$QEMU_DIR" >&2
        exit 1
    fi
    cp "$QEMU_DIR/qemu-system-arm" "$APP_BIN/qemu-system-arm"
    chmod +x "$APP_BIN/qemu-system-arm"
    cp "$QEMU_DIR/.nac-patches-sha256" "$APP_BIN/"
    for extra in PROJECT-LICENSE.txt QEMU-COPYING.txt runtime-libraries.txt; do
        if [ -f "$QEMU_DIR/$extra" ]; then
            cp "$QEMU_DIR/$extra" "$APP_LICENSES/$extra"
        fi
    done
    if [ -d "$QEMU_DIR/share" ]; then
        cp -R "$QEMU_DIR/share" "$APPDIR/usr/share/qemu"
    fi
fi

# App icon (prefer generated high-res PNG, fall back to minimal SVG)
if [ -f "$REPO_ROOT/packaging/assets/icon.png" ]; then
    APP_ICONS_PNG="$APPDIR/usr/share/icons/hicolor/512x512/apps"
    mkdir -p "$APP_ICONS_PNG"
    cp "$REPO_ROOT/packaging/assets/icon.png" "$APPDIR/psa-nac-emulator.png"
    cp "$REPO_ROOT/packaging/assets/icon.png" "$APP_ICONS_PNG/psa-nac-emulator.png"
    cp "$REPO_ROOT/packaging/assets/icon.png" "$APPDIR/.DirIcon"
else
    cat > "$APPDIR/psa-nac-emulator.svg" <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <rect width="128" height="128" rx="22" fill="#19191b"/>
  <rect x="14" y="26" width="100" height="62" rx="10" fill="#222225" stroke="#9c56d9" stroke-width="4"/>
</svg>
EOF
    cp "$APPDIR/psa-nac-emulator.svg" "$APP_ICONS/psa-nac-emulator.svg"
fi

# Desktop entry
cat > "$APPDIR/psa-nac-emulator.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=PSA NAC Emulator
Comment=PSA NAC head-unit emulator (patched QEMU + launcher)
Exec=psa-nac-emulator
Icon=psa-nac-emulator
Categories=Development;Emulator;
Terminal=false
EOF
cp "$APPDIR/psa-nac-emulator.desktop" "$APP_DESKTOP_DIR/psa-nac-emulator.desktop"

# AppRun entry point
cat > "$APPDIR/AppRun" <<'EOF'
#!/bin/sh
# AppRun entry point for PSA NAC Emulator AppImage
# SPDX-License-Identifier: GPL-3.0-or-later

set -eu

HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
APP_DIR="$HERE/usr/share/psa-nac-emulator"
NATIVE_LAUNCHER="$HERE/usr/bin/psa-nac-launcher"
LOG_FILE="${XDG_STATE_HOME:-$HOME/.local/state}/psa-nac-emulator/launcher.log"
VENV_DIR="$HOME/.local/share/psa-nac-emulator/venv"
VENV_PY="$VENV_DIR/bin/python3"

mkdir -p "$(dirname -- "$LOG_FILE")" 2>/dev/null || true
log() {
    printf '[%s] %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ' 2>/dev/null || printf 'now')" "$*" >>"$LOG_FILE" 2>/dev/null || true
}

if [ ! -t 2 ]; then
    # Best-effort log capture: a read-only home must not prevent launch.
    if { : >>"$LOG_FILE"; } 2>/dev/null; then
        exec 2>>"$LOG_FILE"
    fi
fi

log "Starting PSA NAC Emulator AppRun"

export PATH="$HERE/usr/bin:$PATH"
export NAC_REPO_ROOT="$APP_DIR"
export NAC_PREPARE_BIN="$HERE/usr/bin/psa-nac-prepare-assets"
if [ -x "$HERE/usr/bin/qemu-system-arm" ]; then
    export NAC_QEMU_BIN="$HERE/usr/bin/qemu-system-arm"
    # Both the launchers and run-native-qemu.sh understand NAC_QEMU. Keep an
    # explicit caller override, otherwise prefer the verified bundled binary
    # over an older ~/nac-qemu-native build.
    export NAC_QEMU="${NAC_QEMU:-$HERE/usr/bin/qemu-system-arm}"
fi
export PYTHONPATH="$APP_DIR${PYTHONPATH:+:$PYTHONPATH}"

# Priority 1: Bundled native Rust launcher (zero Python dependency).
if [ -x "$NATIVE_LAUNCHER" ]; then
    log "Launching native binary: $NATIVE_LAUNCHER"
    exec "$NATIVE_LAUNCHER" "$@"
fi

# Helper: find a Python interpreter that can import PySide6.
find_pyside6_python() {
    for candidate in python3 /usr/bin/python3 "$VENV_PY"; do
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
    for candidate in python3 /usr/bin/python3; do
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
    if command -v zenity >/dev/null 2>&1; then
        zenity --error --title="PSA NAC Emulator" --text="$1" >/dev/null 2>&1 || true
    elif command -v kdialog >/dev/null 2>&1; then
        kdialog --title "PSA NAC Emulator" --error "$1" >/dev/null 2>&1 || true
    fi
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
if [ ! -t 1 ] && [ -f "$APP_DIR/launcher/main.py" ] && (command -v zenity >/dev/null 2>&1 || command -v kdialog >/dev/null 2>&1); then
    BASE_PYTHON="$(find_base_python || true)"
    if [ -z "$BASE_PYTHON" ]; then
        ERR_MSG="PSA NAC Emulator requires Python 3 with PySide6 to open the graphical launcher, but python3 was not found.

Install Python 3 and try again.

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

    CONFIRMED=0
    if command -v zenity >/dev/null 2>&1; then
        if zenity --question --title="PSA NAC Emulator" --ok-label="Install PySide6 & Launch" --cancel-label="Cancel" --text="$PROMPT_MSG" >/dev/null 2>&1; then
            CONFIRMED=1
        fi
    elif command -v kdialog >/dev/null 2>&1; then
        if kdialog --title "PSA NAC Emulator" --yesno "$PROMPT_MSG" --yes-label "Install PySide6 & Launch" --no-label "Cancel" >/dev/null 2>&1; then
            CONFIRMED=1
        fi
    fi

    if [ "$CONFIRMED" -eq 1 ]; then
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

You can also run the CLI script directly:
  \"$APP_DIR/run-native-qemu.sh\" --help

Log: $LOG_FILE"

log "PySide6 not found; falling back to CLI instructions"
printf '%s\n\n' "$MSG" >&2
if [ -x "$APP_DIR/run-native-qemu.sh" ]; then
    exec "$APP_DIR/run-native-qemu.sh" --help
fi
exit 1
EOF
chmod +x "$APPDIR/AppRun"
# The desktop entry's Exec=psa-nac-emulator must resolve to a real executable
# inside the AppImage, whether a launcher resolves it from AppDir root or
# $PATH (which AppRun puts at usr/bin). Keep both paths as thin AppRun aliases.
ln -sf AppRun "$APPDIR/psa-nac-emulator"
cat > "$APP_BIN/psa-nac-emulator" <<'EOF'
#!/bin/sh
# AppImage entry-point alias for the desktop Exec=psa-nac-emulator line.
HERE="$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)"
exec "$HERE/AppRun" "$@"
EOF
chmod +x "$APP_BIN/psa-nac-emulator"

APPIMAGE_PATH="$OUT_DIR/$APPIMAGE_NAME"
rm -f "$APPIMAGE_PATH"

ARCH="$ARCH" APPIMAGE_EXTRACT_AND_RUN=1 "$APPIMAGETOOL" "$APPDIR" "$APPIMAGE_PATH"
chmod +x "$APPIMAGE_PATH"

printf 'Built %s\n' "$APPIMAGE_PATH"
if [ "$NO_QEMU_BUILD" = 1 ]; then
    printf 'WARNING: %s was built WITHOUT QEMU (ALLOW_MISSING_QEMU=1), dry-run artifact, not for release. See BUILD-NOTE-NO-QEMU.txt at the AppImage root.\n' "$APPIMAGE_PATH" >&2
fi
