#!/bin/sh
# Build emulator-rt/guest/libNacMockVehicle.so from nac_mock_vehicle.c.
#
# self-contained: mirrors the exact -nostdlib / glibc-2.18 ABI pattern used by
# tools/prepare_rt.py for libNacRegReply.so and libNacDbusCall.so.  Run from the
# repo root (or anywhere; paths are resolved from this file):
#
#   sh emulator-rt/guest-src/build_mock_vehicle.sh
#
# tools/prepare_rt.py does NOT invoke this yet (W2 file ownership forbids
# editing the shared builder).  The one-line hook for the lead is:
#   build_mock_vehicle()  right after build_dbus_call() in prepare_rt.py's main
# or simply call this script once before `prepare_rt.py`.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
EMU="$ROOT/emulator-rt"
ZIG="$ROOT/tools/zig/zig"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
SRC="$EMU/guest-src/nac_mock_vehicle.c"
OBJ="$EMU/build/mock_vehicle.o"
OUT="$EMU/guest/libNacMockVehicle.so"

[ -x "$ZIG" ] || { echo "build_mock_vehicle: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_mock_vehicle: missing $SRC" >&2; exit 1; }
[ -f "$ROOTFS/usr/lib/libdbus-1.so.3" ] || { echo "build_mock_vehicle: missing guest libdbus" >&2; exit 1; }
mkdir -p "$EMU/build"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
  -fPIC -c -o "$OBJ" "$SRC"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
  -o "$OUT" "$OBJ" \
  "$ROOTFS/usr/lib/libdbus-1.so.3" "$ROOTFS/lib/libc.so.6"

echo "libNacMockVehicle built: $OUT ($(wc -c < "$OUT") bytes)"
nm -D "$OUT" 2>/dev/null | grep -E ' U (dbus|poll|time|localtime)' | head -5 || true
