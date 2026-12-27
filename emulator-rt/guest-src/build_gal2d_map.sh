#!/bin/sh
# ARM build for the guest-side blitter-window preload (nac_gal2d_map.c).
#
# Produces libNacGal2dMap.so, preloaded ONLY into the stock compositor
# (wayland.service.d/zz-gal-shim.conf, packed by tools/build_gal_shim_overlay.py)
# where its constructor maps the nac-gal2d MMIO page and exports
# NAC_GAL2D_MMIO for the software libGAL shim. Not a drop-in replacement for
# anything: nothing links against it, so its symbol surface is free.
#
# NAC_GAL2D_MAP_SRC / NAC_GAL2D_MAP_OUT override the source and artifact,
# NAC_GAL_ROOTFS the read-only unpacked rootfs used for libc.so.6.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
SRC="${NAC_GAL2D_MAP_SRC:-$ROOT/emulator-rt/guest-src/nac_gal2d_map.c}"
OUT="${NAC_GAL2D_MAP_OUT:-$ROOT/emulator-rt/guest/libNacGal2dMap.so}"
if [ ! -s "$SRC" ]; then
    echo "build_gal2d_map: nac_gal2d_map.c not delivered yet: $SRC" >&2
    exit 3
fi

ZIG="${NAC_GAL_ZIG:-}"
if [ -z "$ZIG" ]; then
    for candidate in "${NAC_ASSETS:-$ROOT}/tools/zig/zig" "$ROOT/tools/zig/zig" \
                     "$HOME/Documents/peugeot/tools/zig/zig"; do
        if [ -x "$candidate" ]; then ZIG="$candidate"; break; fi
    done
fi
if [ ! -x "$ZIG" ]; then
    echo "build_gal2d_map: no Zig toolchain; set NAC_GAL_ZIG" >&2
    exit 1
fi

rootfs_rel=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
rootfs="${NAC_GAL_ROOTFS:-}"
if [ -z "$rootfs" ]; then
    for candidate in "${NAC_ASSETS:-$ROOT}" "$ROOT" "$HOME/Documents/peugeot"; do
        if [ -s "$candidate/$rootfs_rel/lib/libc.so.6" ]; then
            rootfs="$candidate/$rootfs_rel"
            break
        fi
    done
fi
if [ -z "$rootfs" ] || [ ! -s "$rootfs/lib/libc.so.6" ]; then
    echo "build_gal2d_map: guest libc.so.6 missing; set NAC_GAL_ROOTFS to the unpacked guest rootfs" >&2
    exit 1
fi

export ZIG_CACHE_DIR="${ZIG_CACHE_DIR:-/tmp/zig-cache}"
export ZIG_GLOBAL_CACHE_DIR="${ZIG_GLOBAL_CACHE_DIR:-/tmp/zig-global-cache}"
export TMPDIR="${TMPDIR:-/tmp}"
work=$(mktemp -d "$TMPDIR/nac-gal2d-map.XXXXXXXX")
trap 'rm -f "$work/map.o" "$work/libNacGal2dMap.so"; rmdir "$work"' EXIT

"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -O2 \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fPIC -c -o "$work/map.o" "$SRC"

# Lazy binding for eglibc 2.18, same link style as the other guest helpers.
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -soname libNacGal2dMap.so \
    -o "$work/libNacGal2dMap.so" "$work/map.o" "$rootfs/lib/libc.so.6"
mkdir -p "$(dirname "$OUT")"
mv "$work/libNacGal2dMap.so" "$OUT"
sha=$(shasum -a 256 "$OUT" | cut -d' ' -f1)
echo "NAC_GAL2D_MAP_BUILD src=$SRC out=$OUT bytes=$(wc -c <"$OUT" | tr -d ' ') sha256=$sha"
