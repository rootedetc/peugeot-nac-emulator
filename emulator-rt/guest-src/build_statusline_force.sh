#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_statusline_force.c"
OBJ="$ROOT/emulator-rt/build/statusline_force.o"
# Built into BOTH trees: stock-overlay/helpers (packed into the stock lane's
# rt-stock-full.cpio.gz) and guest/ (packed by prepare_rt.py into the
# diagnostic lane's rt.cpio.gz as /tmp/nac/libNacStatuslineForce.so, so
# NAC_RT_STATUSLINE_FORCE=1 works there too).
OUT="$ROOT/emulator-rt/guest/stock-overlay/helpers/libNacStatuslineForce.so"
OUT_DIAG="$ROOT/emulator-rt/guest/libNacStatuslineForce.so"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
# The staged minimal bundle has no libpthread.so.0; then link against
# libc+libdl only (pthread_create stays undefined and resolves at runtime
# from the HMI process's own libpthread; --allow-shlib-undefined permits it).
ROOTFS_LIB="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib"
[ -d "$ROOTFS_LIB" ] || ROOTFS_LIB=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib
if [ -e "$ROOTFS_LIB/libpthread.so.0" ]; then
    LINK_LIBS="$ROOTFS_LIB/libpthread.so.0 $ROOTFS_LIB/libdl.so.2 $ROOTFS_LIB/libc.so.6"
else
    LINK_LIBS="$ROOTFS_LIB/libdl.so.2 $ROOTFS_LIB/libc.so.6"
fi
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" $LINK_LIBS
cp -f "$OUT" "$OUT_DIAG"
echo "libNacStatuslineForce built: $OUT and $OUT_DIAG ($(wc -c <"$OUT") bytes)"
