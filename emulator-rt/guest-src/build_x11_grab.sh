#!/bin/sh
# Build the opt-in Xvfb root-window grab preload (diagnostic only).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_x11_grab.c"
OBJ="$ROOT/emulator-rt/build/x11_grab.o"
OUT="$ROOT/emulator-rt/guest/libNacX11Grab.so"
MESA="$ROOT/emulator-rt/guest/mesa/lib"
GUESTLIBC="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$MESA/libX11.so.6" "$GUESTLIBC"
echo "libNacX11Grab built: $OUT ($(wc -c <"$OUT") bytes)"
