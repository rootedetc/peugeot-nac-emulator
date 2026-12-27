#!/bin/sh
# Build the optional DrumSlayers-derived ARM guest preload.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO=$(CDPATH= cd -- "$HERE/../.." && pwd)
ASSETS=${NAC_ASSETS:-$REPO}
ZIG="$ASSETS/tools/zig/zig"
ROOTFS="$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -x "$ZIG" ] || { echo "Missing Zig: $ZIG" >&2; exit 1; }
[ -f "$ROOTFS/lib/libc.so.6" ] && [ -f "$ROOTFS/lib/libdl.so.2" ] || { echo 'Missing guest libc or libdl' >&2; exit 1; }
mkdir -p "$REPO/emulator-rt/build" "$REPO/emulator-rt/guest"
ZIG_CACHE_DIR=${ZIG_CACHE_DIR:-/tmp/zig-cache} ZIG_GLOBAL_CACHE_DIR=${ZIG_GLOBAL_CACHE_DIR:-/tmp/zig-global-cache} \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -fno-unwind-tables -fno-asynchronous-unwind-tables -fPIC \
  -c "$HERE/nac_fb2_shim.c" -o "$REPO/emulator-rt/build/nac_fb2_shim.o"
ZIG_CACHE_DIR=${ZIG_CACHE_DIR:-/tmp/zig-cache} ZIG_GLOBAL_CACHE_DIR=${ZIG_GLOBAL_CACHE_DIR:-/tmp/zig-global-cache} \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -nostdlib -shared -Wl,-z,lazy \
  -Wl,--hash-style=both -Wl,--allow-shlib-undefined \
  -o "$REPO/emulator-rt/guest/libNacfb2Shim.so" "$REPO/emulator-rt/build/nac_fb2_shim.o" \
  "$ROOTFS/lib/libdl.so.2" "$ROOTFS/lib/libc.so.6"
