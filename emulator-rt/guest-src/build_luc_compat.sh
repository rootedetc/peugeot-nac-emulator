#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="${NAC_ASSETS:-$ROOT}/tools/zig/zig"
[ -x "$ZIG" ] || { echo "Missing Zig compiler: $ZIG" >&2; exit 1; }
mkdir -p "$ROOT/emulator-rt/guest"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fPIC -shared -Wl,-z,lazy -o "$ROOT/emulator-rt/guest/libNacLucCompat.so" \
    "$ROOT/emulator-rt/guest-src/nac_luc_compat.c" -ldl
