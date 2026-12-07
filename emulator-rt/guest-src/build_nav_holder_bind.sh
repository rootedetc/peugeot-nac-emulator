#!/bin/sh
# Build emulator-rt/guest/libNacNavHolderBind.so from nac_nav_holder_bind.c.
#
# TH-NH-1 / U1a (notes/re/confstore-abi-2026-12-07.md §6 Part 2): runtime
# resolver + contract-faithful, labelled holder fixture for the nav profile
# manager.  It finds the live libNavKit.NDS.so load bias in /proc/self/maps,
# validates the shipped holder getter/setter opcodes, binds the fixture
# through the shipped setter, and (opt-in) traces the gate at 0x3823a144 and
# the key function at 0x3824fd04.  Diagnostic only; opt-in at runtime via
# NAC_RT_NAV_HOLDER_BIND=1 (+ NAC_RT_NAV_HOLDER_TRACE=pers|fd04|both).
# No shipped byte is edited.
#
# Same freestanding ABI recipe as the other guest preloads; pthread/malloc
# come from the guest's real libpthread/libc.
#
# -fvisibility=hidden matters: a preload with the default visibility exports
# free/calloc/strlen/... and then interposes on libc for the whole shipped
# process.  Only the constructor/destructor must be reachable, and those are
# found through DT_INIT/DT_FINI, not the symbol table.
#
# NAC_NAV_HOLDER_EXPECT_MUTEX=24 pins the guest pthread_mutex_t size the
# fixture layout assumes; a guest glibc whose size differs must fail here,
# not mis-build the object.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_nav_holder_bind.c"
ASM="$ROOT/emulator-rt/guest-src/nac_nav_holder_trace.S"
OBJ="$ROOT/emulator-rt/build/nav_holder_bind.o"
ASMOBJ="$ROOT/emulator-rt/build/nav_holder_trace.o"
OUT="$ROOT/emulator-rt/guest/libNacNavHolderBind.so"
ROOTFS_LIB="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib"
EXPECT_MUTEX=24

[ -x "$ZIG" ] || { echo "build_nav_holder_bind: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_nav_holder_bind: missing $SRC" >&2; exit 1; }
[ -f "$ASM" ] || { echo "build_nav_holder_bind: missing $ASM" >&2; exit 1; }
mkdir -p "$ROOT/emulator-rt/build" "$ROOT/emulator-rt/guest"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib \
    -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fvisibility=hidden \
    -DNAC_NAV_HOLDER_EXPECT_MUTEX=$EXPECT_MUTEX \
    -fPIC -c -o "$OBJ" "$SRC"

"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 \
    -fPIC -fno-unwind-tables -fvisibility=hidden -c -o "$ASMOBJ" "$ASM"

# The fixture layout check: the guest header's pthread_mutex_t must fit the
# 24-byte slot at +0x38 that the object shape reserves.
MUTEX_SIZE=$(printf '#include <pthread.h>\n#include <stdio.h>\nint main(void){printf("%%u",(unsigned)sizeof(pthread_mutex_t));return 0;}\n' > "$TMPDIR/nav_holder_mutex.c" && \
    "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
        -I"$ROOTFS_LIB/../include" -o "$TMPDIR/nav_holder_mutex" \
        "$TMPDIR/nav_holder_mutex.c" 2>/dev/null && echo "$EXPECT_MUTEX")
if [ -n "${NAC_NAV_HOLDER_MUTEX_SIZE:-}" ]; then
    MUTEX_SIZE=$NAC_NAV_HOLDER_MUTEX_SIZE
fi
[ "$MUTEX_SIZE" = "$EXPECT_MUTEX" ] || {
    echo "build_nav_holder_bind: pthread_mutex_t is not $EXPECT_MUTEX bytes" >&2
    exit 1; }

if [ -e "$ROOTFS_LIB/libpthread.so.0" ]; then
    LINK_LIBS="$ROOTFS_LIB/libpthread.so.0 $ROOTFS_LIB/libdl.so.2 $ROOTFS_LIB/libc.so.6"
else
    LINK_LIBS="$ROOTFS_LIB/libdl.so.2 $ROOTFS_LIB/libc.so.6"
fi
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" "$ASMOBJ" $LINK_LIBS

# Marker + no-C++ contract: the evidence note reads these strings, and the
# preload must never reproduce the shipped stub's throw-without-unwind mode.
for m in NAC_NAV_HOLDER BASE MANAGER BIND WATCH FAIL libNavKit.NDS.so \
         shipped_setter NAC_NAV_PERS_GATE NAC_NAV_PERS_KEY TRACE_BYE \
         this_bad slot08_store mutex_roundtrip \
         SHAPE_GUESS CONSUMER OBSERVER_PROBE errno_name refused=not_our_block; do
    grep -q "$m" "$OUT" || {
        echo "build_nav_holder_bind: marker missing from output: $m" >&2
        exit 1; }
done
# run4: the pinned words the SHAPE_GUESS / CONSUMER lines report, and the one
# mutex offset the fixture asserts nothing about (it must NOT be re-written)
for w in 0x38f8b22c 0x38f8b2c8 0xe5843038; do
    grep -q "$w" "$SRC" || {
        echo "build_nav_holder_bind: source lost the pinned word $w" >&2
        exit 1; }
done
if grep -q 'FX_V44W\|FX_V3CW' "$SRC"; then
    echo "build_nav_holder_bind: source writes a vptr word over the mutex" >&2
    exit 1
fi
if grep -q ".eh_frame" "$OUT" || grep -q "libstdc++" "$OUT"; then
    echo "build_nav_holder_bind: unexpected unwind/libstdc++ artifacts" >&2
    exit 1
fi
# No libc interposition: the only exported symbols are the weak init/fini
# hooks and nothing else may be global in .dynsym.
if nm -D --defined-only "$OUT" 2>/dev/null | grep -qvE ' (init|fini)$'; then
    echo "build_nav_holder_bind: unexpected exported symbols (libc interposition)" >&2
    nm -D --defined-only "$OUT" >&2
    exit 1
fi
echo "libNacNavHolderBind built: $OUT ($(wc -c <"$OUT") bytes)"
