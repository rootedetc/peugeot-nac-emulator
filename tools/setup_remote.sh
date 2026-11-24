#!/bin/sh
# Best-effort setup for a fresh Linux/macOS checkout. Does not use sudo and does
# not download the firmware (see FIRMWARE.md). Safe to re-run.
set -eu
cd -- "$(dirname "$0")/.."
ROOT=$(pwd)
ZIG_VERSION=0.14.1

say() { printf '\n== %s ==\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }

say "host tools"
for c in python3 curl tar; do
    have "$c" || { echo "MISSING: $c" >&2; exit 1; }
done
if ! have qemu-system-arm; then
    echo "qemu-system-arm not found. Options:"
    echo "  - use an environment image with QEMU preinstalled"
    echo "  - macOS:  brew install qemu"
    echo "  - Debian: sudo apt install qemu-system-arm"
    echo "  - no sudo: tools/install_qemu_local.sh (extracts .debs into ~/.local/qemu)"
    echo "  then set NAC_QEMU=/path/to/qemu-system-arm if needed"
else
    echo "qemu: $(command -v qemu-system-arm)"
fi
have zstd || echo "WARN: zstd not found (needed for the minimal boot bundle)"
have gh || echo "WARN: gh not found (needed to download the private boot bundle)"

say "python deps"
python3 -m pip install --user -r requirements.txt
# Optional: the vendored UBI reader (poetry project; pip can build it)
if [ -d repos/ubi_reader ]; then
    python3 -m pip install --user -e repos/ubi_reader || \
        echo "WARN: ubi_reader install failed; see repos/ubi_reader/README.md"
fi

say "Zig $ZIG_VERSION"
if [ -x tools/zig/zig ]; then
    echo "already present: $(tools/zig/zig version 2>/dev/null || echo tools/zig/zig)"
else
    os=$(uname -s); arch=$(uname -m)
    case "$os-$arch" in
        Darwin-arm64)  file=zig-aarch64-macos-$ZIG_VERSION.tar.xz ;;
        Darwin-x86_64) file=zig-x86_64-macos-$ZIG_VERSION.tar.xz ;;
        Linux-x86_64)  file=zig-x86_64-linux-$ZIG_VERSION.tar.xz ;;
        Linux-aarch64|Linux-arm64) file=zig-aarch64-linux-$ZIG_VERSION.tar.xz ;;
        *) echo "no Zig mapping for $os-$arch; install manually into tools/zig/" >&2; file= ;;
    esac
    if [ -n "$file" ]; then
        tmp=$(mktemp -d "${TMPDIR:-/tmp}/zig.XXXXXX")
        trap 'rm -rf "$tmp"' EXIT
        # Prefer the private boot-assets release (no ziglang.org needed on the
        # remote); fall back to the official download.
        if command -v gh >/dev/null 2>&1; then
            gh release download boot-assets -R "${NAC_BOOT_REPO:-rootedetc/peugeot-nac-emulator}" \
                -p "$file" -O "$tmp/zig.tar.xz" --clobber 2>/dev/null || true
        fi
        if [ ! -s "$tmp/zig.tar.xz" ]; then
            curl -L --retry 3 "https://ziglang.org/download/$ZIG_VERSION/$file" -o "$tmp/zig.tar.xz"
        fi
        tar -xf "$tmp/zig.tar.xz" -C "$tmp"
        rm -rf tools/zig
        mkdir -p tools
        mv "$tmp"/zig-* tools/zig
        chmod +x tools/zig/zig
        echo "installed: $(tools/zig/zig version)"
    fi
fi

say "assets"
python3 tools/check_assets.py || true

cat <<'EOF'

Next:
  1. Assets: see FIRMWARE.md / RELEASE-ASSETS.md
       gh release download boot-assets -R rootedetc/peugeot-nac-emulator
       tools/fetch_boot_bundle.sh             # rootfs/kernel/libs/assets
       tools/fetch_prebuilt_initrd.sh         # optional prebuilt rt*.cpio.gz
       # or the full public firmware: tools/fetch_firmware.sh
  2. Host self-tests (no QEMU):
       python3 tools/nac_multistream.py
       python3 tools/nac_tile_router.py
  3. Build + run (after assets):
       NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
       ./run-real.sh --skip-build             # macOS/AppKit viewer
       # remote Linux: add the headless runner first (CODEX-REMOTE-PROMPT.md T0)
EOF
