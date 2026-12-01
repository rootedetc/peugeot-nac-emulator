#!/bin/sh
# Build the guest-side read-only RCT (resource table) lister.
# Used by services.d/18-profile-key-probe.sh to answer "is ERG_OVIP_PROFILE_NAME_N
# a row of the RCT the persistence client opens for this app?" inside the guest,
# where sqlite3 does not exist. Read-only: it opens the file, never writes.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_rct_ls.c"
OBJ="$ROOT/emulator-rt/build/rct_ls.o"
OUT="$ROOT/emulator-rt/guest/nac-rct-ls"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi --entry _start \
    --dynamic-linker /lib/ld-linux-armhf.so.3 --allow-shlib-undefined \
    -o "$OUT" "$OBJ" "$ROOTFS/lib/libc.so.6"
echo "nac-rct-ls built: $OUT ($(wc -c <"$OUT") bytes)"
