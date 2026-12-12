#!/bin/sh
# build_gal_soft2d.sh --- targeted build of the separately delivered software
# libGAL shim (nac_gal_soft2d.c) for the stock wayland lane.
#
# Contract: notes/re/winston-fbdev-design-2026-12-12.md option B — the shim
# implements exactly the 32 libGAL symbols libwlxs-viv-output.so imports
# (verified list in that note §2.4). This script compiles ONE C file with zig
# cc into libGAL.so; it never runs prepare_rt.py and never touches firmware
# bytes. Static companion check:
#   python3 tools/check_gal_shim_abi.py <built libGAL.so>
#
# Source resolution (the shim source is delivered separately by the libGAL
# shim lane, not written here):
#   1. $NAC_GAL_SOFT2D_SRC (explicit delivery path), else
#   2. emulator-rt/guest-src/nac_gal_soft2d.c (canonical delivery path).
# Output: $NAC_GAL_SOFT2D_OUT (default emulator-rt/guest/libGAL.so,
# gitignored — built artifacts are never committed).
#
# Rollback: delete the built file; the launcher only stages it when
# NAC_STOCK_GAL_SHIM=1.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)

ZIG="${NAC_GAL_ZIG:-}"
if [ -z "$ZIG" ]; then
    if [ -x "$ROOT/tools/zig/zig" ]; then
        ZIG="$ROOT/tools/zig/zig"
    elif [ -x "$HOME/Documents/peugeot/tools/zig/zig" ]; then
        ZIG="$HOME/Documents/peugeot/tools/zig/zig"
    else
        echo "build_gal_soft2d: no zig toolchain (looked at tools/zig/zig and" \
             "~/Documents/peugeot/tools/zig/zig; override with NAC_GAL_ZIG)" >&2
        exit 1
    fi
fi

SRC="${NAC_GAL_SOFT2D_SRC:-$ROOT/emulator-rt/guest-src/nac_gal_soft2d.c}"
OUT="${NAC_GAL_SOFT2D_OUT:-$ROOT/emulator-rt/guest/libGAL.so}"

if [ ! -s "$SRC" ]; then
    echo "build_gal_soft2d: nac_gal_soft2d.c not delivered yet" >&2
    echo "  looked at: $SRC" >&2
    echo "  point NAC_GAL_SOFT2D_SRC at the delivered source and retry" >&2
    exit 3
fi

mkdir -p "$(dirname "$OUT")"
export ZIG_CACHE_DIR="${ZIG_CACHE_DIR:-/tmp/zig-cache}"
export ZIG_GLOBAL_CACHE_DIR="${ZIG_GLOBAL_CACHE_DIR:-/tmp/zig-global-cache}"
export TMPDIR="${TMPDIR:-/tmp}"

# Same target as every other guest build in this repo (kernel 3.10 / glibc
# 2.18 / cortex-a9). -shared + -fPIC; libc (memcpy/malloc, NEON stringops)
# links from the zig sysroot. Extra libs only if the delivered shim needs
# them: NAC_GAL_EXTRA_LIBS="-lm".
# shellcheck disable=SC2086
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fPIC -shared -Wl,-soname,libGAL.so \
    ${NAC_GAL_EXTRA_LIBS:-} \
    -o "$OUT" "$SRC"

sha=$(shasum -a 256 "$OUT" | cut -d' ' -f1)
echo "NAC_GAL_SOFT2D_BUILD src=$SRC out=$OUT bytes=$(wc -c <"$OUT" | tr -d ' ') sha256=$sha"
