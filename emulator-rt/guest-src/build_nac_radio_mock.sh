#!/bin/sh
# Build the W3 mock radio middleware against the firmware's glibc 2.18 ABI.
#
# The shared prepare_rt.py build does not know this file yet (one-line wiring
# for the lead: add a build_radio_mock() call next to build_regreply(), or run
# this script before tools/prepare_rt.py). The resulting
#   emulator-rt/guest/libNacRadioMock.so
# is packed into rt.cpio.gz by prepare_rt.py's normal guest/ walk.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
FW="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
ZIG="$ROOT/tools/zig/zig"
OBJ="$ROOT/emulator-rt/build/radio_mock.o"
OUT="$ROOT/emulator-rt/guest/libNacRadioMock.so"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fPIC \
    -c -o "$OBJ" "$ROOT/emulator-rt/guest-src/nac_radio_mock.c"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$FW/usr/lib/libdbus-1.so.3" "$FW/lib/libc.so.6"
echo "libNacRadioMock built: $OUT ($(wc -c <"$OUT") bytes)"
