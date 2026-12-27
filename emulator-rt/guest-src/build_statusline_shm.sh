#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ASSETS=${NAC_ASSETS:-$ROOT}
ZIG="$ASSETS/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_statusline_shm.c"
OBJ=${NAC_STATUSLINE_OBJ:-"$ROOT/emulator-rt/build/statusline_shm.o"}
OUT=${NAC_STATUSLINE_OUT:-"$ROOT/emulator-rt/guest/stock-overlay/helpers/libNacStatuslineShm.so"}
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$(dirname "$OBJ")" "$(dirname "$OUT")"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -lc -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6"
echo "libNacStatuslineShm built: $OUT ($(wc -c <"$OUT") bytes)"
