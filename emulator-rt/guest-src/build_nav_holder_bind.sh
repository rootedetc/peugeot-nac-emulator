#!/bin/sh
# Build emulator-rt/guest/libNacNavHolderBind.so from nac_nav_holder_bind.c.
#
# TH-NH-1: runtime resolver + labelled holder fixture for the merged REA
# verdict (notes/re/nds-rc139-profile-dependency-2026-12-06.md).  It finds the
# live libNavKit.NDS.so load bias in /proc/self/maps, validates the shipped
# holder getter/setter opcodes, and only then binds the fixture through the
# shipped setter.  Diagnostic only; opt-in at runtime via
# NAC_RT_NAV_HOLDER_BIND=1.  No shipped byte is edited.
#
# Same freestanding ABI recipe as the other guest preloads; pthread/malloc
# come from the guest's real libpthread/libc.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_nav_holder_bind.c"
OBJ="$ROOT/emulator-rt/build/nav_holder_bind.o"
OUT="$ROOT/emulator-rt/guest/libNacNavHolderBind.so"
ROOTFS_LIB="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib"

[ -x "$ZIG" ] || { echo "build_nav_holder_bind: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_nav_holder_bind: missing $SRC" >&2; exit 1; }
mkdir -p "$ROOT/emulator-rt/build" "$ROOT/emulator-rt/guest"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib \
    -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"

if [ -e "$ROOTFS_LIB/libpthread.so.0" ]; then
    LINK_LIBS="$ROOTFS_LIB/libpthread.so.0 $ROOTFS_LIB/libdl.so.2 $ROOTFS_LIB/libc.so.6"
else
    LINK_LIBS="$ROOTFS_LIB/libdl.so.2 $ROOTFS_LIB/libc.so.6"
fi
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" $LINK_LIBS

# Marker + no-C++ contract: the evidence note reads these strings, and the
# preload must never reproduce the shipped stub's throw-without-unwind mode.
for m in NAC_NAV_HOLDER BASE MANAGER BIND WATCH FAIL libNavKit.NDS.so \
         shipped_setter; do
    grep -q "$m" "$OUT" || {
        echo "build_nav_holder_bind: marker missing from output: $m" >&2
        exit 1; }
done
if grep -q ".eh_frame" "$OUT" || grep -q "libstdc++" "$OUT"; then
    echo "build_nav_holder_bind: unexpected unwind/libstdc++ artifacts" >&2
    exit 1
fi
echo "libNacNavHolderBind built: $OUT ($(wc -c <"$OUT") bytes)"
