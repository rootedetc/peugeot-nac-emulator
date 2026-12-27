#!/bin/sh
# ARM build for the minimal NavKitApp holder-bind + shipped FDWatcher preload.
#
# Produces libNacNavHolderBind.so, preloaded ONLY into navkit.service
# (zz-nac-stock-nav.conf) when nac.nav_start=1 / --nav-map is active.
# No shipped firmware/QML/binary bytes are edited; no text pages are written.
#
# NAC_NAV_HOLDER_SRC / NAC_NAV_HOLDER_OUT / NAC_NAV_HOLDER_OBJ override paths;
# NAC_NAV_HOLDER_ZIG and NAC_NAV_HOLDER_ROOTFS override toolchain/sysroot.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SRC="${NAC_NAV_HOLDER_SRC:-$ROOT/emulator-rt/guest-src/nac_nav_holder_bind.c}"
OUT="${NAC_NAV_HOLDER_OUT:-$ROOT/emulator-rt/guest/libNacNavHolderBind.so}"
OBJ="${NAC_NAV_HOLDER_OBJ:-}"
EXPECT_MUTEX=24

[ -s "$SRC" ] || { echo "build_nav_holder_bind: missing $SRC" >&2; exit 1; }

ZIG="${NAC_NAV_HOLDER_ZIG:-}"
if [ -z "$ZIG" ]; then
    for candidate in "${NAC_ASSETS:-$ROOT}/tools/zig/zig" "$ROOT/tools/zig/zig" \
                     "$HOME/Documents/peugeot/tools/zig/zig"; do
        if [ -x "$candidate" ]; then ZIG="$candidate"; break; fi
    done
fi
[ -x "$ZIG" ] || { echo "build_nav_holder_bind: no Zig toolchain; set NAC_NAV_HOLDER_ZIG" >&2; exit 1; }

rootfs_rel=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
rootfs="${NAC_NAV_HOLDER_ROOTFS:-}"
if [ -z "$rootfs" ]; then
    for candidate in "${NAC_ASSETS:-$ROOT}" "$ROOT" "$HOME/Documents/peugeot"; do
        if [ -s "$candidate/$rootfs_rel/lib/libc.so.6" ] && \
           [ -s "$candidate/$rootfs_rel/lib/libpthread.so.0" ]; then
            rootfs="$candidate/$rootfs_rel"
            break
        fi
    done
fi
if [ -z "$rootfs" ] || [ ! -s "$rootfs/lib/libc.so.6" ] || [ ! -s "$rootfs/lib/libpthread.so.0" ]; then
    echo "build_nav_holder_bind: guest libc.so.6/libpthread.so.0 missing; set NAC_NAV_HOLDER_ROOTFS" >&2
    exit 1
fi
ROOTFS_LIB="$rootfs/lib"

export ZIG_CACHE_DIR="${ZIG_CACHE_DIR:-/tmp/zig-cache}"
export ZIG_GLOBAL_CACHE_DIR="${ZIG_GLOBAL_CACHE_DIR:-/tmp/zig-global-cache}"
export TMPDIR="${TMPDIR:-/tmp}"
work=$(mktemp -d "$TMPDIR/nac-nav-holder.XXXXXXXX")
trap 'rm -f "$work/nav_holder_bind.o" "$work/mutex_chk.o" "$work/mutex_chk.c" "$work/libNacNavHolderBind.so"; rmdir "$work"' EXIT

obj_out="${OBJ:-$work/nav_holder_bind.o}"
mkdir -p "$(dirname "$obj_out")" "$(dirname "$OUT")"

# Compile-time check that arm-linux.3.10.0-gnueabihf.2.18 pthread_mutex_t is 24 B.
cat > "$work/mutex_chk.c" <<EOF
#include <pthread.h>
_Static_assert(sizeof(pthread_mutex_t) == $EXPECT_MUTEX, "pthread_mutex_t size mismatch");
EOF
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -c -o "$work/mutex_chk.o" "$work/mutex_chk.c"

"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib \
    -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fvisibility=hidden \
    -DNAC_NAV_HOLDER_EXPECT_MUTEX=$EXPECT_MUTEX \
    -fPIC -c -o "$obj_out" "$SRC"

if [ -e "$ROOTFS_LIB/libdl.so.2" ]; then
    LINK_LIBS="$ROOTFS_LIB/libpthread.so.0 $ROOTFS_LIB/libdl.so.2 $ROOTFS_LIB/libc.so.6"
else
    LINK_LIBS="$ROOTFS_LIB/libpthread.so.0 $ROOTFS_LIB/libc.so.6"
fi
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -soname libNacNavHolderBind.so \
    -o "$work/libNacNavHolderBind.so" "$obj_out" $LINK_LIBS

# Required marker contract (parsed by witness + offline tests).
for m in NAC_NAV_HOLDER BASE MANAGER BIND WATCH FAIL libNavKit.NDS.so \
         shipped_setter slot08_store mutex_roundtrip FDWATCH OBSERVER_PROBE \
         SLOT8 NULSTORE refused=not_our_block; do
    grep -q "$m" "$work/libNacNavHolderBind.so" || {
        echo "build_nav_holder_bind: missing marker $m" >&2
        exit 1
    }
done
if grep -q "libstdc++" "$work/libNacNavHolderBind.so"; then
    echo "build_nav_holder_bind: unexpected libstdc++ reference" >&2
    exit 1
fi
# Ensure no accidental libc symbol exports / interposition.
if command -v nm >/dev/null 2>&1; then
    extra=$(nm -D --defined-only "$work/libNacNavHolderBind.so" 2>/dev/null || true)
    if [ -n "$extra" ]; then
        echo "build_nav_holder_bind: unexpected exported symbols:" >&2
        echo "$extra" >&2
        exit 1
    fi
fi

mv "$work/libNacNavHolderBind.so" "$OUT"
chmod 0755 "$OUT"
sha=$(shasum -a 256 "$OUT" | cut -d' ' -f1)
echo "NAC_NAV_HOLDER_BUILD src=$SRC out=$OUT bytes=$(wc -c <"$OUT" | tr -d ' ') sha256=$sha"
