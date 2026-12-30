#!/bin/sh
set -eu
src="$(dirname "$0")/nac_gles_bridge_client.c"
out=${1:?supply output library path}
obj=$(mktemp -d)
trap 'rm -f "$obj"/*.o "$obj/ng_commands.h"; rmdir "$obj"' EXIT
set -- "$src"
if [ "${NAC_GLES_DISPATCH:-0}" = 1 ]; then
    python3 "$(dirname "$0")/../../tools/gles_bridge/schema.py" > "$obj/ng_commands.h"
    set -- "$@" "$(dirname "$0")/nac_gles_bridge_dispatch.c"
fi
if [ "${NAC_GLES_HOST:-0}" = 1 ]; then
    "${CC:-cc}" -I"$obj" -std=c11 -O2 -Wall -Wextra -Werror -fPIC -shared "$@" -ldl -o "$out"
    exit
fi
assets=${NAC_ASSETS:-$HOME/Documents/peugeot}
zig=${NAC_GAL_ZIG:-$assets/tools/zig/zig}
root=${NAC_GAL_ROOTFS:-$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root}
for src do
"$zig" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -O2 \
    -I"$obj" -fPIC -fno-stack-protector -c "$src" -o "$obj/$(basename "$src").o"
done
set -- "$obj"/*.o "$root/lib/libc.so.6"
if [ "${NAC_GLES_DISPATCH:-0}" = 1 ]; then
    set -- "$@" "$root/lib/libpthread.so.0" "$root/lib/libdl.so.2" "$root/lib/ld-linux-armhf.so.3"
fi
"$zig" ld.lld -m armelf_linux_eabi -shared --hash-style=both --no-undefined \
    --allow-shlib-undefined -soname libNacGlesBridge.so -o "$out" "$@"
