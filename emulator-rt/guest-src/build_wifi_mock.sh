#!/bin/sh
# Build emulator-rt/guest/libNacWifiMock.so from nac_wifi_mock.c.
#
# Same toolchain/ABI recipe as build_mock_vehicle.sh / build_mms_mock.sh: zig,
# -nostdlib, the guest glibc 2.18 ABI, a shared object linked against the
# guest's real libdbus-1.so.3 + libc.so.6. Nothing from the firmware is
# modified; the two guest libraries are only linked against, read-only.
#
# The .so is a PRELOAD into a sacrificial `busybox sleep` (see
# emulator-rt/guest/services.d/41-wifi-mock.sh); its constructor only does
# anything when NAC_WIFI_MOCK=1.
#
#   sh emulator-rt/guest-src/build_wifi_mock.sh            # cross-compile
#   sh emulator-rt/guest-src/build_wifi_mock.sh hostcheck  # host syntax only
#
# tools/prepare_rt.py calls build_wifi_mock() which runs this script.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
# The toolchain and the firmware tree are gitignored, so a linked worktree may
# not have them. NAC_ROOT names a checkout that does (the main clone):
#   NAC_ROOT=/path/to/peugeot sh emulator-rt/guest-src/build_wifi_mock.sh
# The firmware is only READ (two guest .so files are linked against); nothing
# under it is written.
ASSETS=${NAC_ROOT:-$ROOT}
ZIG="$ASSETS/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_wifi_mock.c"
OBJ="$ROOT/emulator-rt/build/wifi_mock.o"
OUT="$ROOT/emulator-rt/guest/libNacWifiMock.so"
ROOTFS="$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"

if [ "${1:-}" = "hostcheck" ]; then
    CC=${CC:-cc}
    CC_BIN=${CC%% *}
    command -v "$CC_BIN" >/dev/null 2>&1 || {
        echo "build_wifi_mock: no host cc ($CC_BIN)" >&2; exit 1; }
    # Syntax/semantics only, against the SAME -nostdlib declarations the guest
    # build uses. The helper cannot be linked on the host on purpose: under the
    # guest build its D-Bus entry points resolve to the ARM libdbus-1.so.3
    # only (the host recorder in tests/ is the offline test path).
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
mkdir -p "$ROOT/emulator-rt/build" "$ROOT/emulator-rt/guest"

export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib \
    -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$ROOTFS/usr/lib/libdbus-1.so.3" "$ROOTFS/lib/libc.so.6"
echo "libNacWifiMock built: $OUT ($(wc -c <"$OUT") bytes)"
"$ZIG" objdump -p "$OUT" 2>/dev/null \
    | sed -n 's/^ *NEEDED *//p' | tr '\n' ' ' | sed 's/^/NEEDED: /' || true
echo
