#!/bin/sh
# Build the optional PCL registry-default preload for the ARM guest.
# Deploy it in an application's LD_PRELOAD after staging the library; the CSV
# is read from the guest filesystem and is never bundled by this script.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
ASSETS=${NAC_ASSETS:-$ROOT}
ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="$ASSETS/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="${NAC_ASSETS:-$REPO}/tools/zig/zig"
ROOTFS="$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$ROOTFS" ] || ROOTFS="${NAC_ASSETS:-$REPO}/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -x "$ZIG" ] || { echo "build_erg_defaults: missing zig" >&2; exit 1; }
[ -f "$ROOTFS/lib/libc.so.6" ] && [ -f "$ROOTFS/lib/libdl.so.2" ] || {
    echo "build_erg_defaults: missing guest libc or libdl" >&2; exit 1;
}
mkdir -p "$ROOT/emulator-rt/build"
OBJ="$ROOT/emulator-rt/build/erg_defaults.o"
OUT="$ROOT/emulator-rt/guest/libNacErgDefaults.so"
ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
  -fPIC -c -o "$OBJ" "$HERE/nac_erg_defaults.c"
ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
  -o "$OUT" "$OBJ" "$ROOTFS/lib/libdl.so.2" "$ROOTFS/lib/libc.so.6"
echo "libNacErgDefaults built: $OUT"
