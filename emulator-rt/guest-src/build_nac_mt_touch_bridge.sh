#!/bin/sh
# build_nac_mt_touch_bridge.sh --- build the W64 evdev -> uinput MT bridge.
#
# Two artefacts from one source (emulator-rt/guest-src/nac_mt_touch_bridge.c):
#
#   * ARM  (default): arm-linux-gnueabihf, glibc 2.18 ABI, cortex_a9, linked
#     against the SHIPPED libc so it runs unmodified on the stock rootfs. This
#     is the binary run-native-qemu.sh packs into the W64 RAM cpio.
#   * HOST (NAC_MT_HOST_OUT=...): the same source built for this machine, used
#     by tests/test_nac_mt_touch_bridge.py to execute `--replay` and assert the
#     exact emitted MT-protocol-B event stream offline (no QEMU, no guest).
#
# The bridge is RAM-only guest tooling for the QEMU lane; nothing here touches
# firmware, NAND, eMMC or SWL bytes (vehicle_tested=false, installable=false).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
FW="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$FW" ] || FW=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG=/Users/marko/Documents/peugeot/tools/zig/zig
SRC="$ROOT/emulator-rt/guest-src/nac_mt_touch_bridge.c"
OUT=${NAC_MT_OUT:-$ROOT/emulator-rt/build/nac-mt-touch-bridge}
HOST_OUT=${NAC_MT_HOST_OUT:-}
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

[ -x "$ZIG" ] || { echo "build_nac_mt_touch_bridge: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_nac_mt_touch_bridge: missing $SRC" >&2; exit 1; }

mkdir -p "${OUT%/*}"

# --- ARM guest binary (shipped libc, like the other guest helpers) ----------
# zig cc supplies the glibc-2.18 crt/entry objects and the 2.18 symbol-version
# stubs for this triple, so the binary binds to the SHIPPED
# /lib/ld-linux-armhf.so.3 + /lib/libc-2.18.so at run time with no extra
# library of its own (the other guest helpers use the same ABI).
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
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
