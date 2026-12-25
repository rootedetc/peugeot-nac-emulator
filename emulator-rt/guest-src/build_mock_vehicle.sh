#!/bin/sh
# Build emulator-rt/guest/libNacMockVehicle.so from nac_mock_vehicle.c.
#
# self-contained: mirrors the exact -nostdlib / glibc-2.18 ABI pattern used by
# tools/prepare_rt.py for libNacRegReply.so and libNacDbusCall.so.  Run from the
# repo root (or anywhere; paths are resolved from this file):
#
#   sh emulator-rt/guest-src/build_mock_vehicle.sh          # build in place
#   sh emulator-rt/guest-src/build_mock_vehicle.sh --check  # build to /tmp,
#                                                          # verify markers,
#                                                          # diff against tracked
#
# NAC_MOCK_VEHICLE_OUT (and NAC_MOCK_VEHICLE_OBJ) redirect the build, the way
# build_statusline_shm.sh's NAC_STATUSLINE_OUT does: run-native-qemu.sh builds
# the helper into its own temp dir and packs it as
# nac-full/helpers/libNacMockVehicle.so, so a boot never inherits the copy
# baked into rt-stock-full.cpio.gz (that stale copy is what made CarInfo push
# the DateTime group every 2 s and spam the 115200 console).
#
# tools/prepare_rt.py calls this from build_guest_libs() (always for this lib:
# its knobs are exactly what a run turns on, so the image must never carry a
# manual leftover). --check never writes the tracked guest binary: it prints
# both SHA-256 values and exits 3 when they differ (i.e. "prepare_rt must
# rebuild the guest image"), 0 when identical, 1 on a build/marker failure.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
CHECK=0
[ "${1:-}" = "--check" ] && CHECK=1
EMU="$ROOT/emulator-rt"
# tools/zig and firmware/ are gitignored in worktrees: fall back to the repo
# this worktree came from (same rule as build_profile_mock.sh).
ASSETS="${NAC_ASSETS:-$ROOT}"
ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG="$ASSETS/tools/zig/zig"
[ -x "$ZIG" ] || ZIG=/Users/marko/Documents/peugeot/tools/zig/zig
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$ROOTFS" ] || ROOTFS="$ASSETS/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$ROOTFS" ] || ROOTFS=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
SRC="$EMU/guest-src/nac_mock_vehicle.c"

[ -x "$ZIG" ] || { echo "build_mock_vehicle: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_mock_vehicle: missing $SRC" >&2; exit 1; }
[ -f "$ROOTFS/usr/lib/libdbus-1.so.3" ] || { echo "build_mock_vehicle: missing guest libdbus" >&2; exit 1; }
[ -f "$ROOTFS/lib/libc.so.6" ] || { echo "build_mock_vehicle: missing guest libc" >&2; exit 1; }

if [ "$CHECK" = 1 ]; then
    BUILD=/tmp/nac-mock-vehicle-check
    mkdir -p "$BUILD"
    OBJ="$BUILD/mock_vehicle.o"
    OUT="$BUILD/libNacMockVehicle.so"
else
    BUILD="$EMU/build"
    OUT=${NAC_MOCK_VEHICLE_OUT:-$EMU/guest/libNacMockVehicle.so}
    OBJ=${NAC_MOCK_VEHICLE_OBJ:-$BUILD/mock_vehicle.o}
    mkdir -p "$BUILD" "$(dirname "$OUT")" "$(dirname "$OBJ")"
fi

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
  -fPIC -c -o "$OBJ" "$SRC"

ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp \
  "$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
  -o "$OUT" "$OBJ" \
  "$ROOTFS/usr/lib/libdbus-1.so.3" "$ROOTFS/lib/libc.so.6"

# Contract guard: the opt-in knob markers implemented by the source must be in
# the built binary. This is the guard the climate-c run (2026-12-09) lacked:
# the packed prebuilt had none of SENSOR_RENAME while the source implemented it.
for m in NAC_MOCK_VEHICLE_SENSOR_RENAME NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED \
         NAC_MOCK_VEHICLE_PEER_RELISTEN NAC_MOCK_VEHICLE_OBSERVE \
         NAC_MOCK_CLIMATE NAC_MOCK_CLIMATE_STATUS \
         NAC_MOCK_DRIVE NAC_MOCK_DRIVE_STATUS NAC_MOCK_VEHICLE_TELEMETRY \
         NAC_SENSOR_REGISTER NAC_SENSOR_NOTIFY NAC_SENSOR_NOTIFY_SENT \
         NAC_MOCK_VEHICLE_NAV_SOCK NAC_MOCK_VEHICLE_NAV_MQ getGNSSSockAddress \
         NAC_MOCK_VEHICLE_DONE; do
    grep -q "$m" "$OUT" || { echo "build_mock_vehicle: missing $m in $OUT" >&2; exit 1; }
done
echo "libNacMockVehicle built: $OUT ($(wc -c < "$OUT") bytes)"
nm -D "$OUT" 2>/dev/null | grep -E ' U (dbus|poll|time|localtime)' | head -5 || true

if [ "$CHECK" = 1 ]; then
    TRACKED="$EMU/guest/libNacMockVehicle.so"
    new=$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$OUT")
    echo "build_mock_vehicle: rebuilt=$new"
    if [ -f "$TRACKED" ]; then
        old=$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$TRACKED")
        echo "build_mock_vehicle: tracked=$old path=$TRACKED"
        [ "$new" = "$old" ] && { echo "build_mock_vehicle: IDENTICAL"; exit 0; }
        echo "build_mock_vehicle: DIFFERS - prepare_rt must rebuild the guest image" >&2
        exit 3
    fi
    echo "build_mock_vehicle: no tracked guest binary at $TRACKED"
fi
