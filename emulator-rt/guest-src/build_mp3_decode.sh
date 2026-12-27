#!/bin/sh
# Build nac-mp3-decode for the stock guest (ARM Cortex-A9, Linux 3.10).
#
#   sh emulator-rt/guest-src/build_mp3_decode.sh <output>
#
# The source vendors minimp3 (CC0, emulator-rt/guest-src/third_party/minimp3),
# so the decoder is reproducible from a clean checkout with the repo's pinned
# Zig toolchain (a required asset — tools/check_assets.py).  The binary is
# static (musl) and therefore needs no guest-side libraries.
set -eu

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=${1:?-usage: build_mp3_decode.sh <output>}

zig=${NAC_MP3_ZIG:-}
if [ -z "$zig" ]; then
    if [ -n "${NAC_ASSETS:-}" ] && [ -x "$NAC_ASSETS/tools/zig/zig" ]; then
        zig=$NAC_ASSETS/tools/zig/zig
    elif [ -x "$ROOT/tools/zig/zig" ]; then
        zig=$ROOT/tools/zig/zig
    fi
fi
if [ -z "$zig" ] || [ ! -x "$zig" ]; then
    echo "build_mp3_decode.sh: no Zig toolchain (set NAC_MP3_ZIG or NAC_ASSETS)" >&2
    exit 1
fi

export ZIG_CACHE_DIR=${ZIG_CACHE_DIR:-/tmp/zig-cache}
export ZIG_GLOBAL_CACHE_DIR=${ZIG_GLOBAL_CACHE_DIR:-/tmp/zig-global-cache}
export TMPDIR=${TMPDIR:-/tmp}

"$zig" cc -target arm-linux-musleabihf -mcpu=cortex_a9 -Os -static \
    -I"$ROOT/emulator-rt/guest-src/third_party/minimp3" \
    -o "$OUT" "$ROOT/emulator-rt/guest-src/nac_mp3_decode.c" -lm
chmod 0755 "$OUT"
