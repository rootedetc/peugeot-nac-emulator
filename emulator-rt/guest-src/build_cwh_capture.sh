#!/bin/sh
# Build the wireless-CarPlay harness' AF_PACKET capture helper (guest, ARM):
# emulator-rt/guest/cwh_capture. Same toolchain recipe as the other guest
# helpers (build_carplay_profile.sh): zig cc -nostdlib, linked against the
# rootfs' own libc. No firmware file is touched.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
ZIG="$ROOT/tools/zig/zig"
SRC="$ROOT/emulator-rt/guest-src/cwh_capture.c"
OBJ="$ROOT/emulator-rt/build/cwh_capture.o"
OUT="$ROOT/emulator-rt/guest/cwh_capture"
ROOTFS="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -fno-builtin -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -c -o "$OBJ" "$SRC"
"$ZIG" ld.lld -m armelf_linux_eabi --dynamic-linker /lib/ld-linux-armhf.so.3 \
    --hash-style=both --allow-shlib-undefined --image-base 0x10000 \
    -e _start -o "$OUT" "$OBJ" "$ROOTFS/lib/libc.so.6"

# Entry-point guard: the binary must enter through _start (which reads
# argc/argv from the kernel stack and calls main directly), never straight
# into main.  `-e main` made ld.so jump into main with garbage argc/argv --
# the guest signal 11.  The entry must also not depend on __libc_start_main:
# the gated run showed that path still faulting at entry in this guest.
# readelf is absent on the macOS host, so the ELF header is read directly.
python3 - "$OUT" <<'PY'
import struct, sys
d = open(sys.argv[1], "rb").read()
e_entry = struct.unpack_from("<I", d, 0x18)[0]
if e_entry == 0:
    sys.exit("build_cwh_capture: e_entry is 0; no _start would run")
if b"_start" not in d:
    sys.exit("build_cwh_capture: _start symbol missing from the image")
if b"__libc_start_main" in d:
    sys.exit("build_cwh_capture: unexpected __libc_start_main dependency")
PY
echo "cwh_capture built: $OUT ($(wc -c <"$OUT") bytes)"
