#!/bin/sh
set -eu
src="$(dirname "$0")/nac_dlt_stderr.c"
out=${1:?supply output library path}
set -- -std=c11 -O2 -Wall -Wextra -Werror -fPIC "$src"
if [ "${NAC_DLT_HOST:-0}" = 1 ]; then
    exec "${CC:-cc}" "$@" -shared -o "$out"
fi
assets=${NAC_ASSETS:-$HOME/Documents/peugeot}
zig=${NAC_GAL_ZIG:-$assets/tools/zig/zig}
root=${NAC_GAL_ROOTFS:-$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root}
obj=$(mktemp -d)
trap 'rm -f "$obj/dlt.o"; rmdir "$obj"' EXIT
"$zig" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 \
    -fno-stack-protector "$@" -c -o "$obj/dlt.o"
"$zig" ld.lld -m armelf_linux_eabi -shared --hash-style=both --no-undefined \
    --allow-shlib-undefined -soname libNacDltStderr.so -o "$out" "$obj/dlt.o" \
    "$root/lib/libc.so.6" "$root/lib/ld-linux-armhf.so.3"
