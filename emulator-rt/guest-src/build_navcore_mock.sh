#!/bin/sh
# Build emulator-rt/guest/libNacNavcoreMock.so from nac_navcore_mock.c.
# Same -nostdlib / glibc-2.18 ABI pattern as build_mock_vehicle.sh.
#   sh emulator-rt/guest-src/build_navcore_mock.sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
EMU="$ROOT/emulator-rt"
ZIG="$ROOT/tools/zig/zig"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
SRC="$EMU/guest-src/nac_navcore_mock.c"
OBJ="$EMU/build/navcore_mock.o"
OUT="$EMU/guest/libNacNavcoreMock.so"

[ -x "$ZIG" ] || { echo "build_navcore_mock: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_navcore_mock: missing $SRC" >&2; exit 1; }
[ -f "$ROOTFS/usr/lib/libdbus-1.so.3" ] || {
    echo "build_navcore_mock: missing guest libdbus" >&2; exit 1; }
mkdir -p "$EMU/build"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
  -fPIC -c -o "$OBJ" "$SRC"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
  -o "$OUT" "$OBJ" \
  "$ROOTFS/usr/lib/libdbus-1.so.3" "$ROOTFS/lib/libc.so.6"

echo "libNacNavcoreMock built: $OUT ($(wc -c < "$OUT") bytes)"
