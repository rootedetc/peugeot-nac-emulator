#!/bin/sh
# Build the guest-side read-only RCT (resource table) lister.
# Used by services.d/17-pcl-fixture.sh to answer "is ERG_OVIP_PROFILE_NAME_N
# a row of the RCT the persistence client opens for this app?" inside the guest,
# where sqlite3 does not exist. Read-only: it opens the file, never writes.
#
# Linking: nac_rct_ls_start.S supplies a REAL entry point. A -nostdlib object
# linked with `--entry _start` and no runtime gives entry 0 and faults before
# main() (f3-run5); the start stub hands over to __libc_start_main exactly like
# glibc's ARM crt1.S.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_rct_ls.c"
ASM="$ROOT/emulator-rt/guest-src/nac_rct_ls_start.S"
OBJ="$ROOT/emulator-rt/build/rct_ls.o"
OBJ_START="$ROOT/emulator-rt/build/rct_ls_start.o"
OUT="$ROOT/emulator-rt/guest/nac-rct-ls"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
common="-target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables"
"$ZIG" cc $common -c -o "$OBJ" "$SRC"
"$ZIG" cc $common -c -o "$OBJ_START" "$ASM"
"$ZIG" ld.lld -m armelf_linux_eabi --entry _start \
    --dynamic-linker /lib/ld-linux-armhf.so.3 --allow-shlib-undefined \
    -o "$OUT" "$OBJ_START" "$OBJ" "$ROOTFS/lib/libc.so.6"
# Fail closed: an entry of 0 is exactly the f3-run5 fault.
entry=$(od -An -t x4 -j 24 -N 4 "$OUT" | tr -d ' \n')
if [ "$entry" = "00000000" ]; then
    echo "nac-rct-ls: entry symbol is 0 (linker did not resolve _start)" >&2
    exit 1
fi
echo "nac-rct-ls built: $OUT ($(wc -c <"$OUT") bytes, entry=0x$entry)"
