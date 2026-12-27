#!/bin/sh
# Build the opt-in CarPlay display-profile preload (guest, ARM) into
# emulator-rt/guest/libNacCarPlayProfile.so. Same toolchain recipe as the
# other guest preloads (build_pcl_spy.sh): zig cc -nostdlib, linked against
# the rootfs' own libdl/libc. No firmware file is touched.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ASSETS=${NAC_ASSETS:-$ROOT}
ZIG="$ASSETS/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_carplay_profile.c"
OBJ="$ROOT/emulator-rt/build/carplay_profile.o"
OUT="$ROOT/emulator-rt/guest/libNacCarPlayProfile.so"
ROOTFS="$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -f "$ROOTFS/lib/libc.so.6" ] || ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
    -o "$OUT" "$OBJ" "$ROOTFS/lib/libdl-2.18.so" "$ROOTFS/lib/libc.so.6"
echo "libNacCarPlayProfile built: $OUT ($(wc -c <"$OUT") bytes)"
