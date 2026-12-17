#!/bin/sh
# Build the opt-in observe-only CarPlay init interposer (guest preload).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_carplay_init_spy.c"
OBJ="$ROOT/emulator-rt/build/carplay_init_spy.o"
OUT="$ROOT/emulator-rt/guest/libNacCarPlayInitSpy.so"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
    -o "$OUT" "$OBJ" "$ROOTFS/lib/libdl-2.18.so" "$ROOTFS/lib/libc.so.6"
echo "libNacCarPlayInitSpy built: $OUT ($(wc -c <"$OUT") bytes)"
