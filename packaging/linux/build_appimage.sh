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

if [ ! -x "$QEMU_DIR/qemu-system-arm" ] && [ "${ALLOW_MISSING_QEMU:-0}" != "1" ]; then
    printf 'Error: patched qemu-system-arm not found at %s/qemu-system-arm\n' "$QEMU_DIR" >&2
    printf 'Build it first with: sh tools/build_qemu_native.sh\n' >&2
    printf 'Or set QEMU_DIR=/path/to/nac-qemu-native (or ALLOW_MISSING_QEMU=1 for dry runs).\n' >&2
    exit 1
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
}

copy_repo_tree

# Bundle patched QEMU binary and accompanying license/share files.
if [ -x "$QEMU_DIR/qemu-system-arm" ]; then
    cp "$QEMU_DIR/qemu-system-arm" "$APP_BIN/qemu-system-arm"
    chmod +x "$APP_BIN/qemu-system-arm"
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

export PATH="$HERE/usr/bin:$PATH"
export NAC_REPO_ROOT="$APP_DIR"
if [ -x "$HERE/usr/bin/qemu-system-arm" ]; then
    export NAC_QEMU_BIN="$HERE/usr/bin/qemu-system-arm"
fi
export PYTHONPATH="$APP_DIR${PYTHONPATH:+:$PYTHONPATH}"

if command -v python3 >/dev/null 2>&1 && [ -f "$APP_DIR/launcher/main.py" ] && python3 -c "import PySide6" >/dev/null 2>&1; then
    cd "$APP_DIR"
    exec python3 -m launcher.main "$@"
fi

MSG="PSA NAC Emulator requires Python 3 with PySide6 to open the graphical launcher.

Install PySide6 with:
  pip3 install PySide6

You can also run the CLI script directly:
  \"$APP_DIR/run-native-qemu.sh\" --help"

if [ ! -t 1 ]; then
    if command -v zenity >/dev/null 2>&1; then
        zenity --info --title="PSA NAC Emulator" --text="$MSG" >/dev/null 2>&1 || true
        exit 1
    elif command -v kdialog >/dev/null 2>&1; then
        kdialog --title "PSA NAC Emulator" --msgbox "$MSG" >/dev/null 2>&1 || true
        exit 1
    fi
fi

printf '%s\n\n' "$MSG" >&2
if [ -x "$APP_DIR/run-native-qemu.sh" ]; then
    exec "$APP_DIR/run-native-qemu.sh" --help
fi
exit 1
EOF
chmod +x "$APPDIR/AppRun"

APPIMAGE_PATH="$OUT_DIR/$APPIMAGE_NAME"
rm -f "$APPIMAGE_PATH"

ARCH="$ARCH" APPIMAGE_EXTRACT_AND_RUN=1 "$APPIMAGETOOL" "$APPDIR" "$APPIMAGE_PATH"
chmod +x "$APPIMAGE_PATH"

printf 'Built %s\n' "$APPIMAGE_PATH"
