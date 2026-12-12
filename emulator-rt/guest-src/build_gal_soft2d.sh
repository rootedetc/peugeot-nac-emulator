#!/bin/sh
# Targeted ARM build for the stock Wayland lane, using the guest's eglibc.
# NAC_GAL_SOFT2D_SRC and NAC_GAL_SOFT2D_OUT override the source and artifact.
# NAC_GAL_ROOTFS overrides the read-only unpacked rootfs used for libc.so.6.
# NAC_GAL_FMT_EXACT_HEADER optionally selects a locally generated table.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
SRC="${NAC_GAL_SOFT2D_SRC:-$ROOT/emulator-rt/guest-src/nac_gal_soft2d.c}"
OUT="${NAC_GAL_SOFT2D_OUT:-$ROOT/emulator-rt/guest/libGAL.so}"
if [ ! -s "$SRC" ]; then
    echo "build_gal_soft2d: nac_gal_soft2d.c not delivered yet: $SRC" >&2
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
    echo "build_gal_soft2d: no Zig toolchain; set NAC_GAL_ZIG" >&2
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
    echo "build_gal_soft2d: guest libc.so.6 missing; set NAC_GAL_ROOTFS to the unpacked guest rootfs" >&2
    exit 1
fi

export ZIG_CACHE_DIR="${ZIG_CACHE_DIR:-/tmp/zig-cache}"
export ZIG_GLOBAL_CACHE_DIR="${ZIG_GLOBAL_CACHE_DIR:-/tmp/zig-global-cache}"
export TMPDIR="${TMPDIR:-/tmp}"
work=$(mktemp -d "$TMPDIR/nac-gal-build.XXXXXXXX")
trap 'rm -f "$work/shim.o" "$work/libGAL.so"; rmdir "$work"' EXIT
set --
if [ -n "${NAC_GAL_FMT_EXACT_HEADER:-}" ]; then
    header=$(CDPATH= cd -- "$(dirname "$NAC_GAL_FMT_EXACT_HEADER")" && pwd)
    header="$header/$(basename "$NAC_GAL_FMT_EXACT_HEADER")"
    set -- "-DNAC_GAL_FMT_EXACT_HEADER=\"$header\""
fi
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -O2 \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fPIC "$@" -c -o "$work/shim.o" "$SRC"

# Bind lazily for eglibc 2.18. Use the same link as the guest helper builds.
# shellcheck disable=SC2086
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --no-undefined --allow-shlib-undefined -soname libGAL.so \
    -o "$work/libGAL.so" "$work/shim.o" "$rootfs/lib/libc.so.6" \
    ${NAC_GAL_EXTRA_LIBS:-}
mkdir -p "$(dirname "$OUT")"
mv "$work/libGAL.so" "$OUT"
sha=$(shasum -a 256 "$OUT" | cut -d' ' -f1)
echo "NAC_GAL_SOFT2D_BUILD src=$SRC out=$OUT bytes=$(wc -c <"$OUT" | tr -d ' ') sha256=$sha"
