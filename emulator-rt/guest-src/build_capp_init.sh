#!/bin/sh
# Build emulator-rt/guest/libNacCappInit.so (B6/P5a observation preload).
# Same -nostdlib / glibc-2.18 ABI pattern as build_pcl_seed.sh. The only extra
# dependency is the guest's real libpersistence_client_library.so.7: the shim
# interposes pclInitLibrary/pclKeyGetSize/pclKeyReadData and also runs one
# read-only PCL read in a sacrificial process, so the loader must map the real
# PCL for that process (the app already loads it via libCarPlayAL).
#   sh emulator-rt/guest-src/build_capp_init.sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
EMU="$ROOT/emulator-rt"
ZIG="$ROOT/tools/zig/zig"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
SRC="$EMU/guest-src/nac_capp_init.c"
OBJ="$EMU/build/capp_init.o"
OUT="$EMU/guest/libNacCappInit.so"

[ -x "$ZIG" ] || { echo "build_capp_init: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_capp_init: missing $SRC" >&2; exit 1; }
for f in "$ROOTFS/usr/lib/libpersistence_client_library.so.7" \
         "$ROOTFS/lib/libdl-2.18.so" "$ROOTFS/lib/libc.so.6"; do
    [ -f "$f" ] || { echo "build_capp_init: missing guest lib $f" >&2; exit 1; }
done
mkdir -p "$EMU/build"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables \
  -fno-asynchronous-unwind-tables -fPIC -c -o "$OBJ" "$SRC"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
  -o "$OUT" "$OBJ" \
  "$ROOTFS/usr/lib/libpersistence_client_library.so.7" \
  "$ROOTFS/lib/libdl-2.18.so" "$ROOTFS/lib/libc.so.6"

echo "libNacCappInit built: $OUT ($(wc -c <"$OUT") bytes)"
