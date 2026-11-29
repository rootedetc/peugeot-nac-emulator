#!/bin/sh
# Build the wireless-CarPlay harness' AF_PACKET capture helper (guest, ARM):
# emulator-rt/guest/cwh_capture. Same toolchain recipe as the other guest
# helpers (build_carplay_profile.sh): zig cc -nostdlib, linked against the
# rootfs' own libc. No firmware file is touched.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/cwh_capture.c"
OBJ="$ROOT/emulator-rt/build/cwh_capture.o"
OUT="$ROOT/emulator-rt/guest/cwh_capture"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi --dynamic-linker /lib/ld-linux-armhf.so.3 \
    --hash-style=both --allow-shlib-undefined --image-base 0x10000 \
    -e main -o "$OUT" "$OBJ" "$ROOTFS/lib/libc.so.6"
echo "cwh_capture built: $OUT ($(wc -c <"$OUT") bytes)"
