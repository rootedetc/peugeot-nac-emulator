#!/bin/sh
# Build W4's libNacShmShow.so (master ScreenManager requestShow helper).
# Same -nostdlib / glibc-2.18 ABI pattern as the other guest helpers.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
FW="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$FW" ] || FW=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG=/Users/marko/Documents/peugeot/tools/zig/zig
SRC="$ROOT/emulator-rt/guest-src/nac_shm_show.c"
OBJ="$ROOT/emulator-rt/build/shm_show.o"
OUT="$ROOT/emulator-rt/guest/services.d/libNacShmShow.so"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
[ -x "$ZIG" ] || { echo "build_nac_shm_show: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_nac_shm_show: missing $SRC" >&2; exit 1; }
mkdir -p "$ROOT/emulator-rt/build" "${OUT%/*}"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fPIC \
    -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$FW/usr/lib/libdbus-1.so.3" "$FW/lib/libc.so.6"
echo "libNacShmShow built: $OUT ($(wc -c <"$OUT") bytes)"
