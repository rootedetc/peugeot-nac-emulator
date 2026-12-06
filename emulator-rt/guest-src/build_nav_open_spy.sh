#!/bin/sh
# Build the opt-in nav open/openat spy (guest preload).
#
# Same toolchain/ABI recipe as build_stat_spy.sh: zig, -nostdlib, guest glibc
# 2.18 + libdl, linked as a shared object that is only ever preloaded when
# NAC_RT_NAV_OPEN_SPY=1.  The spy observes and forwards; it never edits a
# shipped byte.  See nac_nav_open_spy.c for the marker grammar and the pinned
# registry window.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_nav_open_spy.c"
OBJ="$ROOT/emulator-rt/build/nav_open_spy.o"
OUT="$ROOT/emulator-rt/guest/libNacNavOpenSpy.so"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

[ -x "$ZIG" ] || { echo "build_nav_open_spy: missing toolchain $ZIG" >&2; exit 1; }
[ -d "$ROOTFS/lib" ] || { echo "build_nav_open_spy: missing guest rootfs $ROOTFS" >&2; exit 1; }

mkdir -p "$ROOT/emulator-rt/build" "$ROOT/emulator-rt/guest"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib \
    -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined \
    -o "$OUT" "$OBJ" "$ROOTFS/lib/libdl-2.18.so" "$ROOTFS/lib/libc.so.6"
echo "libNacNavOpenSpy built: $OUT ($(wc -c <"$OUT") bytes)"
