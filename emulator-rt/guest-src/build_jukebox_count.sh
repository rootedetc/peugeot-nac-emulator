#!/bin/sh
# Build nac-jukebox-count for the stock guest (ARM Cortex-A9, Linux 3.10).
#
#   sh emulator-rt/guest-src/build_jukebox_count.sh <output>
#   NAC_JUKEBOX_COUNT_OUT=... sh emulator-rt/guest-src/build_jukebox_count.sh
#
# Guest ABI: -nostdlib + raw _start + lazy ld.lld against the shipped glibc
# 2.18. A zig-cc BIND_NOW executable segfaults in this guest's ld.so
# (notes/REALTIME-EMU.md:577); libsqlite3.so.0 is resolved via dlopen at
# runtime so the build does not need the proprietary rootfs library.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
OUT=${1:-${NAC_JUKEBOX_COUNT_OUT:-$ROOT/emulator-rt/guest/nac-jukebox-count}}
SRC=$ROOT/emulator-rt/guest-src/nac_jukebox_count.c
ROOTFS=${NAC_JUKEBOX_COUNT_ROOTFS:-}
if [ -z "$ROOTFS" ]; then
    for candidate in "${NAC_ASSETS:-$ROOT}" "$ROOT"; do
        if [ -s "$candidate/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" ]; then
            ROOTFS="$candidate/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
            break
        fi
    done
fi
[ -n "$ROOTFS" ] && [ -s "$ROOTFS/lib/libc.so.6" ] || {
    echo "build_jukebox_count.sh: guest libc.so.6 missing (set NAC_JUKEBOX_COUNT_ROOTFS or NAC_ASSETS)" >&2
    exit 1
}

zig=${NAC_JUKEBOX_COUNT_ZIG:-}
if [ -z "$zig" ]; then
    if [ -n "${NAC_ASSETS:-}" ] && [ -x "$NAC_ASSETS/tools/zig/zig" ]; then
        zig=$NAC_ASSETS/tools/zig/zig
    elif [ -x "$ROOT/tools/zig/zig" ]; then
        zig=$ROOT/tools/zig/zig
    fi
fi
if [ -z "$zig" ] || [ ! -x "$zig" ]; then
    echo "build_jukebox_count.sh: no Zig toolchain (set NAC_JUKEBOX_COUNT_ZIG or NAC_ASSETS)" >&2
    exit 1
fi

export ZIG_CACHE_DIR=${ZIG_CACHE_DIR:-/tmp/zig-cache}
export ZIG_GLOBAL_CACHE_DIR=${ZIG_GLOBAL_CACHE_DIR:-/tmp/zig-global-cache}
export TMPDIR=${TMPDIR:-/tmp}
mkdir -p "$(dirname "$OUT")"
work=$(mktemp -d "$TMPDIR/nac-jukebox-count.XXXXXXXX")
trap 'rm -f "$work/obj.o"; rmdir "$work"' EXIT

"$zig" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fPIC -c -o "$work/obj.o" "$SRC"

"$zig" ld.lld -m armelf_linux_eabi --dynamic-linker /lib/ld-linux-armhf.so.3 \
    --hash-style=both --allow-shlib-undefined --image-base 0x10000 -e _start \
    -o "$OUT" "$work/obj.o" "$ROOTFS/lib/libc.so.6" "$ROOTFS/lib/libdl.so.2"
chmod 0755 "$OUT"
echo "NAC_JUKEBOX_COUNT_BUILD out=$OUT bytes=$(wc -c <"$OUT" | tr -d ' ')"
