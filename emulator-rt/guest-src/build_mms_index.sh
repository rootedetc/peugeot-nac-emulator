#!/bin/sh
# Build emulator-rt/guest/libNacMmsIndex.so from nac_mms_index.c.
#
# Same -nostdlib / glibc-2.18 ABI pattern as build_cas_seed.sh.  The observer
# resolves every real function at run time with dlsym(RTLD_NEXT, ...), so it
# links only against the guest libc + libdl and the indexer under test needs no
# link change.
#
#   sh emulator-rt/guest-src/build_mms_index.sh
#
# Opt-in: nothing preloads it unless the launcher sees NAC_TILE_MMS_INDEX=1,
# and the launcher logs NAC_TILE_MMS_INDEX either way (preload=1/0), so an
# armed switch whose library was not packed is a measured fact, not a silent
# no-op.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
EMU="$ROOT/emulator-rt"
ZIG="$ROOT/tools/zig/zig"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
SRC="$EMU/guest-src/nac_mms_index.c"
OBJ="$EMU/build/mms_index.o"
OUT="$EMU/guest/libNacMmsIndex.so"

[ -x "$ZIG" ] || { echo "build_mms_index: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_mms_index: missing $SRC" >&2; exit 1; }
[ -f "$ROOTFS/lib/libdl-2.18.so" ] || {
    echo "build_mms_index: missing guest libdl" >&2
    exit 1
}
mkdir -p "$EMU/build"

# -fno-builtin: the observer declares its own snprintf/strstr prototypes;
# without it the compiler may fold a call into one the guest libc lacks.
ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables \
  -fno-asynchronous-unwind-tables -fPIC -c -o "$OBJ" "$SRC"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
  -o "$OUT" "$OBJ" "$ROOTFS/lib/libdl-2.18.so" "$ROOTFS/lib/libc.so.6"

echo "libNacMmsIndex built: $OUT ($(wc -c <"$OUT") bytes)"
