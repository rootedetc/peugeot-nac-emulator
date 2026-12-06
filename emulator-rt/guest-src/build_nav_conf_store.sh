#!/bin/sh
# Build emulator-rt/guest/libNacNavConfStore.so from nac_nav_conf_store.c.
#
# Labelled test-double for the REA verdict (see the C file header): a fixture
# IConfidentialValueStore that answers 16 bytes for "DeviceSpecificAESKey" and
# is bound through the shipped holder setter.  Diagnostic only; opt-in at
# runtime via NAC_RT_NAV_CONF_STORE=1.  No shipped byte is edited.
#
# Same freestanding ABI recipe as the other guest preloads; pthread_create is
# linked from the guest's libpthread (or left undefined when the minimal
# bundle has no libpthread.so.0 -- the running Qt app provides it).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_nav_conf_store.c"
OBJ="$ROOT/emulator-rt/build/nav_conf_store.o"
OUT="$ROOT/emulator-rt/guest/libNacNavConfStore.so"
ROOTFS_LIB="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib"

[ -x "$ZIG" ] || { echo "build_nav_conf_store: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_nav_conf_store: missing $SRC" >&2; exit 1; }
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
for m in NAC_NAV_CONF_STORE READY HOLDER DeviceSpecificAESKey \
         test_double=1 fixture=DeviceSpecificAESKey; do
    grep -q "$m" "$OUT" || {
        echo "build_nav_conf_store: marker missing from output: $m" >&2
        exit 1; }
done
if grep -q ".eh_frame" "$OUT" || grep -q "libstdc++" "$OUT"; then
    echo "build_nav_conf_store: unexpected unwind/libstdc++ artifacts" >&2
    exit 1
fi
echo "libNacNavConfStore built: $OUT ($(wc -c <"$OUT") bytes)"
