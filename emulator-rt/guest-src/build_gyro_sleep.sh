#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="${NAC_ASSETS:-$ROOT}/tools/zig/zig"
[ -x "$ZIG" ] || { echo "Missing Zig compiler: $ZIG" >&2; exit 1; }
OUT=${NAC_COMPAT_OUT:-$ROOT/emulator-rt/guest/libNacGyroSleep.so}
mkdir -p "$(dirname "$OUT")"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fPIC -shared -Wl,-z,lazy -o "$OUT" \
    "$ROOT/emulator-rt/guest-src/nac_gyro_sleep.c"
