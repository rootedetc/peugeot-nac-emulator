#!/bin/sh
# build_nac_boot_splash.sh --- build the early-boot progress splash.
#
# Two artefacts from one source (emulator-rt/guest-src/nac_boot_splash.c):
#
#   * ARM (default): statically linked ARM musl (arm-linux-musleabihf),
#     cortex_a9. This is the binary run-native-qemu.sh packs into the
#     interactive-lane RAM cpio. The helper is syscall-only (/dev/fb0 mmap +
#     FBIOGET ioctls, a read-only /dev/kmsg, stat() of the Wayland sentinels),
#     so the static musl build carries no dynamic loader and no shipped-libc
#     ABI dependency.
#   * HOST (NAC_BOOT_SPLASH_HOST_OUT=...): the same source built for this
#     machine, used by tests/test_nac_boot_splash.py against a throwaway raw
#     1920x720 framebuffer file (offline; no QEMU, no guest).
#
# Interactive lanes only: run-native-qemu.sh packs this binary just when
# boot_splash=1 (display=sdl/cocoa). Every headless lane stays boot_splash=0 so
# lit-vs-black framebuffer witnesses never see the splash.
#
# RAM-only guest tooling; nothing here touches firmware, NAND, eMMC or SWL
# bytes.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="${NAC_ASSETS:-$ROOT}/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="$HOME/Documents/peugeot/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_boot_splash.c"
OUT=${NAC_BOOT_SPLASH_OUT:-$ROOT/emulator-rt/build/nac-boot-splash}
AARCH64_OUT=${NAC_BOOT_SPLASH_AARCH64_OUT:-}
HOST_OUT=${NAC_BOOT_SPLASH_HOST_OUT:-}
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

[ -x "$ZIG" ] || { echo "build_nac_boot_splash: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_nac_boot_splash: missing $SRC" >&2; exit 1; }

mkdir -p "${OUT%/*}"

# --- ARM guest binary (static musl, Native mode) ---------------------------
"$ZIG" cc -target arm-linux-musleabihf -mcpu=cortex_a9 -Os -static \
    -fno-stack-protector -fno-unwind-tables \
    -fno-asynchronous-unwind-tables \
    -o "$OUT" "$SRC"
echo "nac-boot-splash (arm) built: $OUT ($(wc -c <"$OUT") bytes)"

# --- optional AArch64 guest binary (static musl, Fast mode) ----------------
if [ -n "$AARCH64_OUT" ]; then
    mkdir -p "${AARCH64_OUT%/*}"
    "$ZIG" cc -target aarch64-linux-musl -Os -static \
        -fno-stack-protector -fno-unwind-tables \
        -fno-asynchronous-unwind-tables \
        -o "$AARCH64_OUT" "$SRC"
    echo "nac-boot-splash (aarch64) built: $AARCH64_OUT ($(wc -c <"$AARCH64_OUT") bytes)"
fi

# --- optional host binary for the offline framebuffer tests ----------------
if [ -n "$HOST_OUT" ]; then
    CC=${NAC_HOST_CC:-cc}
    command -v "$CC" >/dev/null 2>&1 || CC="$ZIG cc"
    mkdir -p "${HOST_OUT%/*}"
    # shellcheck disable=SC2086
    $CC -O1 -o "$HOST_OUT" "$SRC"
    echo "nac-boot-splash (host) built: $HOST_OUT ($(wc -c <"$HOST_OUT") bytes)"
fi
