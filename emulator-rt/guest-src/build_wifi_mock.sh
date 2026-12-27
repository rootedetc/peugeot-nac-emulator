#!/bin/sh
# Build the typed WIFI.MgrService D-Bus provider stand-in
# (emulator-rt/guest-src/nac_wifi_mock.c) against the firmware's glibc 2.18 ABI.
#
# Same -nostdlib pattern as build_mock_vehicle.sh: the cross sysroot has no
# headers, so the dbus/libc entry points are declared in the source. The .so is
# preloaded into a sacrificial `busybox sleep` by the native stock lane's
# nac-mock-wifi wrapper; nothing from the firmware is modified (the guest
# libdbus/libc are only linked against, read-only).
#
#   sh emulator-rt/guest-src/build_wifi_mock.sh            # build in place
#   sh emulator-rt/guest-src/build_wifi_mock.sh hostcheck  # host syntax only
#
# Env:
#   NAC_ASSETS        checkout holding firmware + tools/zig (default: repo)
#   NAC_WIFI_MOCK_OUT output .so path
#   NAC_WIFI_MOCK_OBJ output object path
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
ASSETS=${NAC_ASSETS:-$ROOT}
ZIG="$ASSETS/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_wifi_mock.c"
ROOTFS="$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"

if [ "${1:-}" = "hostcheck" ]; then
    CC=${CC:-cc}
    CC_BIN=${CC%% *}
    command -v "$CC_BIN" >/dev/null 2>&1 || {
        echo "build_wifi_mock: no host cc ($CC_BIN)" >&2; exit 1; }
    # shellcheck disable=SC2086
    $CC -std=c99 -Wall -Wextra -Wno-unused-parameter -Wno-typedef-redefinition \
        -Wno-builtin-requires-header -fsyntax-only "$SRC" \
        && echo "host syntax check OK (UNVERIFIED guest artifact, no-link by design): $SRC"
    exit 0
fi

[ -x "$ZIG" ] || { echo "build_wifi_mock: missing toolchain $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_wifi_mock: missing $SRC" >&2; exit 1; }
[ -f "$ROOTFS/usr/lib/libdbus-1.so.3" ] || {
    echo "build_wifi_mock: missing guest libdbus in $ROOTFS" >&2; exit 1; }
[ -f "$ROOTFS/lib/libc.so.6" ] || {
    echo "build_wifi_mock: missing guest libc in $ROOTFS" >&2; exit 1; }

OUT=${NAC_WIFI_MOCK_OUT:-$ROOT/emulator-rt/guest/libNacWifiMock.so}
OBJ=${NAC_WIFI_MOCK_OBJ:-$ROOT/emulator-rt/build/wifi_mock.o}
mkdir -p "$(dirname "$OUT")" "$(dirname "$OBJ")" 2>/dev/null || true

export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib \
    -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$ROOTFS/usr/lib/libdbus-1.so.3" "$ROOTFS/lib/libc.so.6"
for m in NAC_WIFI_MOCK_NAME_OWNED NAC_WIFI_MOCK_CALL NAC_WIFI_MOCK_REPLY \
         NAC_WIFI_MOCK_SIGNAL NAC_WIFI_MOCK_UNHANDLED; do
    grep -q "$m" "$OUT" || { echo "build_wifi_mock: missing $m in $OUT" >&2; exit 1; }
done
echo "libNacWifiMock built: $OUT ($(wc -c <"$OUT") bytes)"
