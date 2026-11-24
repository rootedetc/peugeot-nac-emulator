#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_statusline_force.c"
OBJ="$ROOT/emulator-rt/build/statusline_force.o"
OUT="$ROOT/emulator-rt/guest/stock-overlay/helpers/libNacStatuslineForce.so"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libpthread.so.0" \
    "$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libdl.so.2" \
    "$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6"
echo "libNacStatuslineForce built: $OUT ($(wc -c <"$OUT") bytes)"
