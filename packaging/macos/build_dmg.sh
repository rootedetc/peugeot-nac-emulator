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
}

copy_repo_tree

# Bundle patched QEMU binary and accompanying license/share files.
if [ -x "$QEMU_DIR/qemu-system-arm" ]; then
    cp "$QEMU_DIR/qemu-system-arm" "$APP_QEMU_DIR/qemu-system-arm"
    chmod +x "$APP_QEMU_DIR/qemu-system-arm"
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

export PATH="/opt/homebrew/bin:/usr/local/bin:$QEMU_DIR:$PATH"
export NAC_REPO_ROOT="$APP_DIR"
if [ -x "$QEMU_DIR/qemu-system-arm" ]; then
    export NAC_QEMU_BIN="$QEMU_DIR/qemu-system-arm"
fi
export PYTHONPATH="$APP_DIR${PYTHONPATH:+:$PYTHONPATH}"

PYTHON_BIN=""
for candidate in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
    if command -v "$candidate" >/dev/null 2>&1; then
        PYTHON_BIN="$(command -v "$candidate")"
        break
    fi
done

if [ -n "$PYTHON_BIN" ] && [ -f "$APP_DIR/launcher/main.py" ] && "$PYTHON_BIN" -c "import PySide6" >/dev/null 2>&1; then
    cd "$APP_DIR"
    exec "$PYTHON_BIN" -m launcher.main "$@"
fi

MSG="PSA NAC Emulator requires Python 3 with PySide6 to open the graphical launcher.

Install PySide6 with:
  pip3 install PySide6

You can also run the CLI script directly from Terminal:
  \"$APP_DIR/run-native-qemu.sh\" --help"

if [ ! -t 1 ] && command -v osascript >/dev/null 2>&1; then
    osascript - "$MSG" <<'APPLESCRIPT' >/dev/null 2>&1 || true
on run argv
    display dialog (item 1 of argv) with title "PSA NAC Emulator" buttons {"OK"} default button "OK"
end run
APPLESCRIPT
    exit 1
fi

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
