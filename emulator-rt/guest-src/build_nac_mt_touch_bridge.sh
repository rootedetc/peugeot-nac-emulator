#!/bin/sh
# build_nac_mt_touch_bridge.sh --- build the W64 evdev -> uinput MT bridge.
#
# Two artefacts from one source (emulator-rt/guest-src/nac_mt_touch_bridge.c):
#
#   * ARM  (default): statically linked ARM musl (arm-linux-musleabihf),
#     cortex_a9. This is the binary run-native-qemu.sh packs into the W64
#     RAM cpio. The bridge is a standalone syscall-only utility
#     (/dev/input/event* -> /dev/uinput), and the static musl build carries
#     no dynamic loader and no dependence on the shipped Continental libc
#     ABI at all.
#   * HOST (NAC_MT_HOST_OUT=...): the same source built for this machine, used
#     by tests/test_nac_mt_touch_bridge.py to execute `--replay` and assert the
#     exact emitted MT-protocol-B event stream offline (no QEMU, no guest).
#
# W67: the previous dynamic glibc-2.18 build crashed inside the shipped
# Continental eglibc 2.18 on the Wave 66 live runs (SIGSEGV in Slot 4), so
# the ARM artefact is now static musl instead of a guest-libc-linked binary.
#
# The bridge is RAM-only guest tooling for the QEMU lane; nothing here touches
# firmware, NAND, eMMC or SWL bytes (vehicle_tested=false, installable=false).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="${NAC_ASSETS:-$ROOT}/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="$HOME/Documents/peugeot/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_mt_touch_bridge.c"
OUT=${NAC_MT_OUT:-$ROOT/emulator-rt/build/nac-mt-touch-bridge}
HOST_OUT=${NAC_MT_HOST_OUT:-}
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

[ -x "$ZIG" ] || { echo "build_nac_mt_touch_bridge: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_nac_mt_touch_bridge: missing $SRC" >&2; exit 1; }

mkdir -p "${OUT%/*}"

# --- ARM guest binary (static musl, no guest libc ABI dependency) -----------
# The bridge only ever opens /dev/input/event* and /dev/uinput and issues
# ioctls/writes, so a fully static musl binary runs on the stock rootfs
# without any dynamic loader or shipped-libc ABI compatibility requirement.
"$ZIG" cc -target arm-linux-musleabihf -mcpu=cortex_a9 -Os -static \
    -fno-stack-protector -fno-unwind-tables \
    -fno-asynchronous-unwind-tables \
    -o "$OUT" "$SRC"
echo "nac-mt-touch-bridge (arm) built: $OUT ($(wc -c <"$OUT") bytes)"

# --- optional host binary for the offline replay tests ----------------------
if [ -n "$HOST_OUT" ]; then
    CC=${NAC_HOST_CC:-cc}
    command -v "$CC" >/dev/null 2>&1 || CC="$ZIG cc"
    mkdir -p "${HOST_OUT%/*}"
    # shellcheck disable=SC2086
    $CC -O1 -o "$HOST_OUT" "$SRC"
    echo "nac-mt-touch-bridge (host) built: $HOST_OUT ($(wc -c <"$HOST_OUT") bytes)"
fi
