#!/bin/sh
# Build emulator-rt/guest/libNacPclSeed.so from nac_pcl_seed.c.
# Same -nostdlib / glibc-2.18 ABI pattern as build_mock_vehicle.sh; the only
# extra dependency is the guest's real libpersistence_client_library.so.7.
#   sh emulator-rt/guest-src/build_pcl_seed.sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
EMU="$ROOT/emulator-rt"
ASSETS="${NAC_ASSETS:-$ROOT}"
ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="$ASSETS/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="${NAC_ASSETS:-$REPO}/tools/zig/zig"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$ROOTFS" ] || ROOTFS="$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$ROOTFS" ] || ROOTFS="${NAC_ASSETS:-$REPO}/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
SRC="$EMU/guest-src/nac_pcl_seed.c"
OBJ="$EMU/build/pcl_seed.o"
OUT="$EMU/guest/libNacPclSeed.so"

[ -x "$ZIG" ] || { echo "build_pcl_seed: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_pcl_seed: missing $SRC" >&2; exit 1; }
[ -f "$ROOTFS/usr/lib/libpersistence_client_library.so.7" ] || {
    echo "build_pcl_seed: missing guest libpersistence_client_library" >&2
    exit 1
}
[ -f "$ROOTFS/usr/lib/libsqlite3.so.0" ] || {
    echo "build_pcl_seed: missing guest libsqlite3" >&2
    exit 1
}
mkdir -p "$EMU/build"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
  -fPIC -c -o "$OBJ" "$SRC"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
  -o "$OUT" "$OBJ" \
  "$ROOTFS/usr/lib/libpersistence_client_library.so.7" \
  "$ROOTFS/usr/lib/libsqlite3.so.0" "$ROOTFS/lib/libc.so.6"

echo "libNacPclSeed built: $OUT ($(wc -c < "$OUT") bytes)"
