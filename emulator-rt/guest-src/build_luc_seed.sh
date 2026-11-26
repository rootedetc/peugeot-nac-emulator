#!/bin/sh
# Build the stock-NSC LUC registration helper (diagnostic lane, opt-in).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_luc_seed.c"
OBJ="$ROOT/emulator-rt/build/luc_seed.o"
OUT="$ROOT/emulator-rt/guest/libNacLucSeed.so"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
    -o "$OUT" "$OBJ" "$ROOTFS/usr/lib/libdbus-1.so.3" "$ROOTFS/lib/libc.so.6"
echo "libNacLucSeed built: $OUT ($(wc -c <"$OUT") bytes)"
