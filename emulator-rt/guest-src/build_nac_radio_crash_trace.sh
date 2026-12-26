#!/bin/sh
# Build the opt-in RadioApp SA_SIGINFO crash-PC logger against firmware glibc 2.18.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ASSETS=${NAC_ASSETS:-$ROOT}
FW="$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$FW" ] || FW="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$FW" ] || FW=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
ZIG="${NAC_ZIG:-$ASSETS/tools/zig/zig}"
[ -x "$ZIG" ] || ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG=/Users/marko/Documents/peugeot/tools/zig/zig
OUT="${1:-$ROOT/emulator-rt/guest/stock-overlay/helpers/libNacRadioCrashTrace.so}"
OBJ=$(mktemp "${TMPDIR:-/tmp}/nac-radio-crash-trace.XXXXXXXX.o")
trap 'rm -f "$OBJ"' EXIT
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR="${TMPDIR:-/tmp}"
mkdir -p "$(dirname "$OUT")"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fPIC \
    -c -o "$OBJ" "$ROOT/emulator-rt/guest-src/nac_radio_crash_trace.c"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$FW/lib/libdl.so.2" "$FW/lib/libc.so.6"
echo "libNacRadioCrashTrace built: $OUT ($(wc -c <"$OUT") bytes)"
