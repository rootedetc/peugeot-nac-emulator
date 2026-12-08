#!/bin/sh
# Build emulator-rt/guest/libNacProfileMock.so from nac_profile_mock.c on the
# host (no prepare_rt, no QEMU): the same arm-linux / -nostdlib / libdbus + libc
# link prepare_rt.build_profile_mock() performs inside the full image build, so
# a change can be (a) compiled, (b) linked and (c) diffed against the tracked
# guest binary here, offline.
#
#   sh emulator-rt/guest-src/build_profile_mock.sh            # build in place
#   sh emulator-rt/guest-src/build_profile_mock.sh --check    # build to /tmp
#                                                             # and diff bytes
#
# --check never writes the tracked guest binary; it prints both SHA-256 values
# and exits 3 when they differ (i.e. "the source changed; the guest image must
# be rebuilt by prepare_rt"). Any other exit code is a build failure.
#
# B8 deterministic delivery is a RUNTIME knob (NAC_PROFILE_DET=1): the same
# binary serves the control arm (knob off = 2026-12 behaviour).
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
CHECK=0
[ "${1:-}" = "--check" ] && CHECK=1
# tools/zig and firmware/ are gitignored in worktrees: fall back to the repo
# this worktree came from (the fleet brief's symlink rule, host side).
ZIG="$ROOT/tools/zig/zig"
[ -x "$ZIG" ] || ZIG=/Users/marko/Documents/peugeot/tools/zig/zig
FWROOT="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
[ -d "$FWROOT" ] || FWROOT=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
SRC="$HERE/nac_profile_mock.c"

[ -x "$ZIG" ] || { echo "build_profile_mock: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_profile_mock: missing $SRC" >&2; exit 1; }
[ -f "$FWROOT/usr/lib/libdbus-1.so.3" ] || {
    echo "build_profile_mock: missing guest libdbus in $FWROOT" >&2; exit 1; }
[ -f "$FWROOT/lib/libc.so.6" ] || {
    echo "build_profile_mock: missing guest libc in $FWROOT" >&2; exit 1; }

if [ "$CHECK" = 1 ]; then
    BUILD=/tmp/nac-profile-mock-check
    mkdir -p "$BUILD"
    OBJ="$BUILD/profile_mock.o"
    OUT="$BUILD/libNacProfileMock.so"
else
    BUILD="$ROOT/emulator-rt/build"
    mkdir -p "$BUILD" "$ROOT/emulator-rt/guest"
    OBJ="$BUILD/profile_mock.o"
    OUT="$ROOT/emulator-rt/guest/libNacProfileMock.so"
fi
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$FWROOT/usr/lib/libdbus-1.so.3" "$FWROOT/lib/libc.so.6"

# Contract guard: the stock markers (the default lane's log readers) and the
# opt-in deterministic markers must all be in the image.
for m in NAC_MOCK_PROFILE_NAME_OWNED NAC_MOCK_PROFILE_REGISTER \
         NAC_MOCK_PROFILE_NOTIFY NAC_PROFILE_MOCK_EDGES \
         NAC_PROFILE_MOCK_REGISTER NAC_PROFILE_MOCK_NOTIFY \
         NAC_PROFILE_MOCK_SKIPPED NAC_PROFILE_MOCK_PROMOTE \
         NAC_PROFILE_MOCK_READY NAC_PROFILE_DET notifyClient; do
    grep -q "$m" "$OUT" || { echo "build_profile_mock: missing $m" >&2; exit 1; }
done
echo "libNacProfileMock built: $OUT ($(wc -c <"$OUT") bytes)"

if [ "$CHECK" = 1 ]; then
    TRACKED="$ROOT/emulator-rt/guest/libNacProfileMock.so"
    new=$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$OUT")
    echo "build_profile_mock: rebuilt=$new"
    if [ -f "$TRACKED" ]; then
        old=$(python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$TRACKED")
        echo "build_profile_mock: tracked=$old path=$TRACKED"
        [ "$new" = "$old" ] && { echo "build_profile_mock: IDENTICAL"; exit 0; }
        echo "build_profile_mock: DIFFERS - prepare_rt must rebuild the guest image" >&2
        exit 3
    fi
    echo "build_profile_mock: no tracked guest binary at $TRACKED"
fi
