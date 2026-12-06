#!/bin/sh
# Build emulator-rt/guest/libNacCasSeed.so from nac_cas_seed.c.
# Same -nostdlib / glibc-2.18 ABI pattern as build_stat_spy.sh.  The only
# dependencies are the guest libdl + libc; MMS_DB_open_database itself is
# resolved at runtime with dlsym(RTLD_NEXT, ...), so the reader library does
# not need to be linked here.
#   sh emulator-rt/guest-src/build_cas_seed.sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
EMU="$ROOT/emulator-rt"
ZIG="$ROOT/tools/zig/zig"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
SRC="$EMU/guest-src/nac_cas_seed.c"
OBJ="$EMU/build/cas_seed.o"
OUT="$EMU/guest/libNacCasSeed.so"

[ -x "$ZIG" ] || { echo "build_cas_seed: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_cas_seed: missing $SRC" >&2; exit 1; }
[ -f "$ROOTFS/lib/libdl-2.18.so" ] || {
    echo "build_cas_seed: missing guest libdl" >&2
    exit 1
}
mkdir -p "$EMU/build"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
  -fPIC -c -o "$OBJ" "$SRC"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
  -o "$OUT" "$OBJ" "$ROOTFS/lib/libdl-2.18.so" "$ROOTFS/lib/libc.so.6"

echo "libNacCasSeed built: $OUT ($(wc -c <"$OUT") bytes)"
