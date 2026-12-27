#!/bin/sh
# Build emulator-rt/guest/libNacProfileProviderMulti.so from
# nac_profile_provider_multi.c.
#
# B8 root cause (notes/re/b8-master-stall-2026-12-07.md §4): a multi-client
# stand-in for com.ovip.afw.ProfileManagement.  The shipped single-client
# libNacProfileMock.so keeps one clientId and one notify counter, so in a boot
# where any other process registers first (or after) the master, the master's
# [0xf5] user-change is either aimed at the wrong id or already spent.
#
# Same -nostdlib pattern as build_mock_vehicle.sh / prepare_rt's
# build_profile_mock: linked against the guest's real libdbus-1.so.3 + libc.
# Nothing preloads it unless NAC_RT_PROFILE_PROVIDER_MULTI=1.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_profile_provider_multi.c"
OBJ="$ROOT/emulator-rt/build/profile_provider_multi.o"
OUT="$ROOT/emulator-rt/guest/libNacProfileProviderMulti.so"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"

[ -x "$ZIG" ] || { echo "build_profile_provider_multi: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_profile_provider_multi: missing $SRC" >&2; exit 1; }
[ -f "$ROOTFS/usr/lib/libdbus-1.so.3" ] || {
    echo "build_profile_provider_multi: missing guest libdbus" >&2; exit 1; }
mkdir -p "$ROOT/emulator-rt/build" "$ROOT/emulator-rt/guest"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fvisibility=hidden -fPIC \
    -c -o "$OBJ" "$SRC"

"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$ROOTFS/usr/lib/libdbus-1.so.3" "$ROOTFS/lib/libc.so.6"

for m in NAC_PROFILE_MULTI_READY NAC_PROFILE_MULTI_REGISTER \
         NAC_PROFILE_MULTI_NOTIFY NAC_PROFILE_MULTI_NAME_BUSY \
         com.ovip.afw.ProfileManagement notifyClient standin=1; do
    grep -q "$m" "$OUT" || { echo "build_profile_provider_multi: missing $m" >&2; exit 1; }
done
echo "libNacProfileProviderMulti built: $OUT ($(wc -c <"$OUT") bytes)"
