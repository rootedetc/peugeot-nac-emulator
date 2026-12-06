#!/bin/sh
# Build the Bluetooth phone-plugin stand-in
# (com.contiautomotive.PhonePlugin_BT) against the firmware's glibc 2.18 ABI.
#
# Same -nostdlib pattern as nac_mms_mock.c / nac_wifi_mock.c: the cross sysroot
# has no headers, so the dbus/libc protos are declared in the source.  The
# result emulator-rt/guest/libNacPhoneMock.so is packed into rt.cpio.gz by
# prepare_rt.py's normal guest/ walk; build_phone_mock() in
# tools/prepare_rt.py performs the same two commands in the full runtime build.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/../.." && pwd)
FW="$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
ZIG="$ROOT/tools/zig/zig"
OBJ="$ROOT/emulator-rt/build/phone_mock.o"
OUT="$ROOT/emulator-rt/guest/libNacPhoneMock.so"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ROOT/emulator-rt/build"
"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -nostdlib -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -fPIC \
    -c -o "$OBJ" "$ROOT/emulator-rt/guest-src/nac_phone_mock.c"
"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -o "$OUT" "$OBJ" \
    "$FW/usr/lib/libdbus-1.so.3" "$FW/lib/libc.so.6"
echo "libNacPhoneMock built: $OUT ($(wc -c <"$OUT") bytes)"
