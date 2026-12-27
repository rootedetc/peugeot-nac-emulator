#!/bin/sh
# Build emulator-rt/guest/libNacProfileProvider.so from nac_profile_provider.c.
# Freestanding guest binary, same -nostdlib / glibc-2.18 ABI pattern as
# build_navcore_mock.sh and build_strlen_guard.sh.  Always-on build (like the
# crash reporter and profile mock): it is opt-in only at *runtime* via
# NAC_RT_PROFILE_PROVIDER=1 in the tile service hook.
#   sh emulator-rt/guest-src/build_profile_provider.sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
EMU="$ROOT/emulator-rt"
ZIG="$ROOT/tools/zig/zig"
SRC="$EMU/guest-src/nac_profile_provider.c"
INC="$EMU/guest-src"
OBJ="$EMU/build/profile_provider.o"
OUT="$EMU/guest/libNacProfileProvider.so"

[ -x "$ZIG" ] || { echo "build_profile_provider: missing $ZIG" >&2; exit 1; }
[ -f "$SRC" ] || { echo "build_profile_provider: missing $SRC" >&2; exit 1; }
mkdir -p "$EMU/build"
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp

"$ZIG" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -Wall -fno-stack-protector -fno-builtin -nostdlib \
    -fno-unwind-tables -fno-asynchronous-unwind-tables -fPIC \
    -I "$INC" -c -o "$OBJ" "$SRC"

"$ZIG" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
    --allow-shlib-undefined -e _start -o "$OUT" "$OBJ" \
    "$ROOT/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc-2.18.so"

# A shared object is what makes this preload-able, but the hook exec's it
# directly, so the loader must find a real entry point: without _start the
# helper exits instantly and prints nothing (first nav run, 2026-11-29).
python3 - "$OUT" <<'PY'
import struct, sys
d = open(sys.argv[1], "rb").read()
e_entry = struct.unpack_from("<I", d, 0x18)[0]
if e_entry == 0:
    sys.exit("build_profile_provider: e_entry is 0; no _start would run")
if b"_start" not in d:
    sys.exit("build_profile_provider: _start symbol missing from the image")
PY

# Contract guard: the markers and the service identity must be in the binary.
for m in NAC_PROFILE_PROVIDER_READY NAC_PROFILE_PROVIDER_REQUEST \
         NAC_PROFILE_PROVIDER_REPLY ActiveUserProfileManager getActiveProfile; do
    grep -q "$m" "$OUT" || {
        echo "build_profile_provider: marker missing from output: $m" >&2
        exit 1; }
done
# Hard guarantee for the lane: the stub's failure mode (a C++ throw that has no
# handler in the engine) cannot be reproduced here.  Two invariants:
#   1. no .eh_frame / .gcc_except_table and no libstdc++ dependency;
#   2. any .ARM.exidx covers only a function prologue (<= 16 bytes), i.e. the
#      linker's NOP unwind entry for main() — never a call site inside the
#      service loop, so a fault there is a synchronous abort, not an unwind.
# (readelf is absent on the macOS host, so the ELF tables are read directly.)
python3 - "$OUT" <<'PY'
import struct, sys
path = sys.argv[1]
d = open(path, "rb").read()
bad = [n for n in (b".eh_frame", b".gcc_except_table", b"libstdc++")
       if n in d]
if bad:
    sys.exit("build_profile_provider: unexpected unwind/stdc++ artifacts: %r" % bad)
e_shoff = struct.unpack_from("<I", d, 0x20)[0]
es, en, si = struct.unpack_from("<HHH", d, 0x2E)
so = e_shoff + si * es
snroff = struct.unpack_from("<I", d, so + 16)[0]
for i in range(en):
    o = e_shoff + i * es
    name, typ, fl, addr, off, size = struct.unpack_from("<IIIIII", d, o)
    e = d.index(b"\0", snroff + name)
    sname = d[snroff + name:e].decode()
    if sname == ".ARM.exidx":
        # Each entry is 8 bytes; the prel31->low-bit word is the function
        # start offset and the second word holds the byte count (bits 0..23).
        for j in range(0, size, 8):
            w0, w1 = struct.unpack_from("<II", d, off + j)
            count = (w1 >> 0) & 0xFFFFFF if (w1 & 0x80000000) == 0 else None
            if count is None or count > 16:
                sys.exit("build_profile_provider: exidx covers a call site "
                         "(%r, count=%r)" % (hex(w0), count))
PY
echo "libNacProfileProvider built: $OUT ($(wc -c <"$OUT") bytes)"
