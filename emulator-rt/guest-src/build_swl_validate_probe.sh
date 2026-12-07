#!/bin/sh
# Build the opt-in SWL verifier driver helper (guest binary).
#
# Same toolchain/ABI recipe as build_mms_mock.sh / build_nav_open_spy.sh: zig,
# -nostdlib, guest glibc 2.18 ABI, executable linked against the guest libc +
# libdl. The SHIPPED libswlprodext.so is never linked - the helper dlopen()s it
# at run time - so this build does not depend on the firmware tree at all and
# stays a plain "guest-side shim" per GOALS §5 rule 5.
#
# Output: emulator-rt/guest/nac-swl-validate-probe (packed by prepare_rt's
# normal guest/ walk; only ever executed when NAC_SWL_VALIDATE_PROBE=1).
#
# The `hostcheck` argument compiles the same source with the HOST compiler for
# a syntax/warning pass only (the result is never shipped, and the host binary
# cannot exercise the ARM library):  sh build_swl_validate_probe.sh hostcheck
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_swl_validate_probe.c"
OBJ="$ROOT/emulator-rt/build/swl_validate_probe.o"
OUT="$ROOT/emulator-rt/guest/nac-swl-validate-probe"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

if [ "${1:-}" = "hostcheck" ]; then
    # CC may carry flags (e.g. CC="cc -Werror"): only the first word is looked up.
    CC=${CC:-cc}
    CC_BIN=${CC%% *}
    command -v "$CC_BIN" >/dev/null 2>&1 || { echo "build_swl_validate_probe: no host cc ($CC_BIN)" >&2; exit 1; }
    # Syntax/semantic check only, against the SAME declarations the -nostdlib
    # guest build uses (no host headers are included in the source). The helper
    # cannot be linked on the host on purpose: its stdout is the guest libc's
    # exported data symbol, which only the ARM runtime provides.
    $CC -std=c99 -Wall -Wextra -Wno-unused-parameter -Wno-builtin-requires-header \
        -Wno-incompatible-library-redeclaration -fsyntax-only "$SRC" \
        && echo "host syntax check OK (UNVERIFIED guest artifact, no-link by design): $SRC"
    exit 0
fi

[ -x "$ZIG" ] || { echo "build_swl_validate_probe: missing toolchain $ZIG" >&2; exit 1; }
[ -d "$ROOTFS/lib" ] || { echo "build_swl_validate_probe: missing guest rootfs $ROOTFS" >&2; exit 1; }

mkdir -p "$ROOT/emulator-rt/build" "$ROOT/emulator-rt/guest"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib \
    -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi --hash-style=both --allow-shlib-undefined \
    -o "$OUT" "$OBJ" "$ROOTFS/lib/libdl-2.18.so" "$ROOTFS/lib/libc.so.6"
echo "nac-swl-validate-probe built: $OUT ($(wc -c <"$OUT") bytes)"
