#!/bin/sh
# Build emulator-rt/guest/libNacMasterGateProbe.so from nac_master_gate_probe.c.
#
# B8 root cause (notes/re/b8-master-stall-2026-12-07.md): a read-only observer
# for the master's org.ovip.uifwk gate - it logs [0xf5]/[0xf6]/[0xf7] from the
# live HMIMaster each time the shipped HMIMaster::notifyHMIMasterInitialized
# runs.  It never writes those bytes, never emits the init signal and never
# answers a D-Bus call; it is inert unless NAC_RT_MASTER_GATE=1 and is loaded
# through NAC_MASTER_PRELOAD (hmi-start.sh master_preload_env) only.
#
# Same freestanding recipe as the other guest preloads (libc + libdl only).
# -fvisibility=hidden is mandatory: a preload that exports fprintf/getenv/...
# would interpose on libc for the whole master process.
#
# Run from anywhere:   sh emulator-rt/guest-src/build_master_gate_probe.sh
# prepare_rt.py calls this (build_master_gate_probe) so the .so ships in the
# runtime image; nothing preloads it without the env knob.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/nac_master_gate_probe.c"
OBJ="$ROOT/emulator-rt/build/master_gate_probe.o"
OUT="$ROOT/emulator-rt/guest/libNacMasterGateProbe.so"
ROOTFS_LIB="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib"

[ -x "$ZIG" ] || { echo "build_master_gate_probe: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_master_gate_probe: missing $SRC" >&2; exit 1; }
mkdir -p "$ROOT/emulator-rt/build" "$ROOT/emulator-rt/guest"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib \
    -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fvisibility=hidden -fPIC -c -o "$OBJ" "$SRC"

"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$ROOTFS_LIB/libdl.so.2" "$ROOTFS_LIB/libc.so.6"

# Marker contract: the evidence note greps these strings verbatim.
for m in NAC_MASTER_GATE_READY NAC_MASTER_GATE_OPCODES \
         NAC_MASTER_GATE_PATCH_REFUSED NAC_MASTER_GATE_ARMED \
         NAC_MASTER_GATE_BEGIN NAC_MASTER_GATE_THIS libHMIMasterLib; do
    grep -q "$m" "$OUT" || { echo "build_master_gate_probe: missing marker $m" >&2; exit 1; }
done
# No libc interposition: only the weak init/fini hooks may be exported.
if nm -D --defined-only "$OUT" 2>/dev/null | grep -qvE ' (init|fini)$'; then
    echo "build_master_gate_probe: unexpected exported symbols" >&2
    nm -D --defined-only "$OUT" >&2
    exit 1
fi
echo "libNacMasterGateProbe built: $OUT ($(wc -c <"$OUT") bytes)"
