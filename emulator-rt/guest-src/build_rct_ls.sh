#!/bin/sh
# Build the guest-side read-only RCT (resource table) lister.
# Used by services.d/17-pcl-fixture.sh to answer "is ERG_OVIP_PROFILE_NAME_N
# a row of the RCT the persistence client opens for this app?" inside the guest,
# where sqlite3 does not exist. Read-only: it opens the file, never writes.
#
# Linking (two dead ends are recorded here so nobody repeats them):
#   - `--entry _start` with no _start gave entry 0 and never ran (f3-run5);
#   - a hand-written _start (glibc crt1 sequence) still faulted (f3-run6):
#     __libc_start_main without the dynamic-loader handshake leaves libc's
#     TLS/errno/_IO_initial state unset, and the guest libc has no crt1/crti.
# What works: enter directly at main() and let the DYNAMIC loader do its normal
# job (entry points are relocated and the interpreter is present, exactly like
# the shipped binaries). Every static in the helper is initialised explicitly
# because no preinit_array runs.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_rct_ls.c"
OBJ="$ROOT/emulator-rt/build/rct_ls.o"
OUT="$ROOT/emulator-rt/guest/nac-rct-ls"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
common="-target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fno-builtin -w"
"$ZIG" cc $common -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi --entry main \
    --dynamic-linker /lib/ld-linux-armhf.so.3 --allow-shlib-undefined \
    -o "$OUT" "$ROOTFS/lib/libc.so.6" "$OBJ"
# Fail closed on the two observables that decided the two failures above:
# a zero entry point, and a missing PT_INTERP (needed for the loader preamble).
entry=$(od -An -t x4 -j 24 -N 4 "$OUT" | tr -d ' \n')
case "$entry" in
    00000000) echo "nac-rct-ls: entry symbol is 0" >&2; exit 1 ;;
esac
if ! grep -q 'ld-linux-armhf.so.3' "$OUT"; then
    echo "nac-rct-ls: no PT_INTERP (/lib/ld-linux-armhf.so.3) - would not run" >&2
    exit 1
fi
echo "nac-rct-ls built: $OUT ($(wc -c <"$OUT") bytes, entry=0x$entry)"
