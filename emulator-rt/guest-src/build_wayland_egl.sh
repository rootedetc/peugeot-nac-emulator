#!/bin/sh
# Targeted ARM build for libNacWaylandEgl.so (Mesa 13.0.6 wl_egl_window ABI)
# using the guest's eglibc 2.18.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
SRC="${NAC_WAYLAND_EGL_SRC:-$ROOT/emulator-rt/guest-src/nac_wayland_egl.c}"
OUT="${NAC_WAYLAND_EGL_OUT:-$ROOT/emulator-rt/guest/libNacWaylandEgl.so}"
if [ ! -s "$SRC" ]; then
    echo "build_wayland_egl: source missing: $SRC" >&2
    exit 3
fi

ZIG="${NAC_GAL_ZIG:-}"
rootfs="${NAC_GAL_ROOTFS:-}"
if [ "${NAC_WAYLAND_EGL_HOST:-0}" != "1" ]; then
    if [ -z "$ZIG" ]; then
        for candidate in "${NAC_ASSETS:-$ROOT}/tools/zig/zig" "$ROOT/tools/zig/zig" \
                         "$HOME/Documents/peugeot/tools/zig/zig"; do
            if [ -x "$candidate" ]; then ZIG="$candidate"; break; fi
        done
    fi
    if [ ! -x "$ZIG" ]; then
        echo "build_wayland_egl: no Zig toolchain; set NAC_GAL_ZIG" >&2
        exit 1
    fi

    rootfs_rel=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
    if [ -z "$rootfs" ]; then
        for candidate in "${NAC_ASSETS:-$ROOT}" "$ROOT" "$HOME/Documents/peugeot"; do
            if [ -s "$candidate/$rootfs_rel/lib/libc.so.6" ]; then
                rootfs="$candidate/$rootfs_rel"
                break
            fi
        done
    fi
    if [ -z "$rootfs" ] || [ ! -s "$rootfs/lib/libc.so.6" ]; then
        echo "build_wayland_egl: guest libc.so.6 missing; set NAC_GAL_ROOTFS" >&2
        exit 1
    fi
fi

export ZIG_CACHE_DIR="${ZIG_CACHE_DIR:-/tmp/zig-cache}"
export ZIG_GLOBAL_CACHE_DIR="${ZIG_GLOBAL_CACHE_DIR:-/tmp/zig-global-cache}"
export TMPDIR="${TMPDIR:-/tmp}"
work=$(mktemp -d "$TMPDIR/nac-wlegl-build.XXXXXXXX")
trap 'rm -f "$work/wlegl.o" "$work/libNacWaylandEgl.so"; rmdir "$work"' EXIT

if [ "${NAC_WAYLAND_EGL_HOST:-0}" = "1" ]; then
    if [ "$(uname -s)" = "Darwin" ]; then
        host_name=$(basename "$OUT")
        "${CC:-cc}" -DNAC_WLEGL_HOST_SMOKE=1 -O2 -dynamiclib -fPIC \
            -Wl,-install_name,@rpath/"$host_name" \
            -o "$work/libNacWaylandEgl.so" "$SRC"
    else
        "${CC:-cc}" -DNAC_WLEGL_HOST_SMOKE=1 -O2 -fPIC -shared \
            -Wl,-soname,libNacWaylandEgl.so \
            -o "$work/libNacWaylandEgl.so" "$SRC"
    fi
else
    "$ZIG" cc -DNAC_WLEGL_ARM32_LAYOUT=1 -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -O2 \
        -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables \
        -fno-asynchronous-unwind-tables -fPIC -c -o "$work/wlegl.o" "$SRC"

    "$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
        --no-undefined --allow-shlib-undefined -soname libNacWaylandEgl.so \
        -o "$work/libNacWaylandEgl.so" "$work/wlegl.o" "$rootfs/lib/libc.so.6"
fi

mkdir -p "$(dirname "$OUT")"
mv "$work/libNacWaylandEgl.so" "$OUT"
sha=$(shasum -a 256 "$OUT" | cut -d' ' -f1)
echo "NAC_WAYLAND_EGL_BUILD src=$SRC out=$OUT bytes=$(wc -c <"$OUT" | tr -d ' ') sha256=$sha"
