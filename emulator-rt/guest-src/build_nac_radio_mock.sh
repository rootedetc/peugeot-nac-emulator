#!/bin/sh
# Build the W3 mock radio middleware against the firmware's glibc 2.18 ABI.
#
# tools/prepare_rt.py's build_guest_libs() rebuilds this from source when the
# packed emulator-rt/guest/libNacRadioMock.so no longer carries a marker the
# source implements (it is packed into rt.cpio.gz by the normal guest walk).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ASSETS=${NAC_ASSETS:-$ROOT}
FW="$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$FW" ] || FW="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$FW" ] || FW=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
ZIG="${NAC_ZIG:-$ASSETS/tools/zig/zig}"
[ -x "$ZIG" ] || ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG=/Users/marko/Documents/peugeot/tools/zig/zig
OUT="${1:-${NAC_RADIO_MOCK_OUT:-$ROOT/emulator-rt/guest/libNacRadioMock.so}}"
OBJ=$(mktemp "${TMPDIR:-/tmp}/nac-radio-mock.XXXXXXXX.o")
trap 'rm -f "$OBJ"' EXIT
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR="${TMPDIR:-/tmp}"
mkdir -p "$(dirname "$OUT")"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fPIC \
    -c -o "$OBJ" "$ROOT/emulator-rt/guest-src/nac_radio_mock.c"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$FW/usr/lib/libdbus-1.so.3" "$FW/lib/libc.so.6"
echo "libNacRadioMock built: $OUT ($(wc -c <"$OUT") bytes)"
