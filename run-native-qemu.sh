#!/bin/sh
# Requires the standard prepare_rt.py assets. NAC_ASSETS may point to a
# populated main checkout when launching from an isolated worktree.
set -eu
cd "$(dirname "$0")"
case ${1:-} in
    --prepare-only) ;;
    '') [ "${NAC_QEMU_GATE_HELD:-}" = 1 ] || {
        echo 'Use sh tools/qemu_gate.sh ./run-native-qemu.sh' >&2; exit 2; } ;;
    *) exit 2 ;;
esac
assets=${NAC_ASSETS:-$PWD}
if [ -z "${NAC_ASSETS:-}" ] && [ ! -d firmware ]; then
    assets=$HOME/Documents/peugeot
fi
img=$assets/firmware/w4-44.07.33.32/emulator/images
base=$assets/emulator-rt/images/rt.cpio.gz
zig=$assets/tools/zig/zig
qemu=$HOME/nac-qemu-native/qemu-system-arm
for file in "$img/board-rt.dtb" "$img/zImage" "$img/rootfs-sd.img" "$base" "$zig" "$qemu"; do
    [ -s "$file" ] || { echo "Missing $file" >&2; exit 1; }
done
tmp=$(mktemp -d /tmp/nac-native.XXXXXXXX)
trap 'rm -rf "$tmp"' EXIT
dtc -qqq -I dtb -O dts -o "$tmp/board.dts" "$img/board-rt.dtb"
cat tools/native-lcdif.dtsi >> "$tmp/board.dts"
dtc -qqq -I dts -O dtb -o "$tmp/board.dtb" "$tmp/board.dts"
mkdir "$tmp/nac"
cp emulator-rt/guest/native-init.sh emulator-rt/guest/native-tablet.sh emulator-rt/guest/rt-start.sh "$tmp/nac/"
chmod +x "$tmp/nac/native-init.sh"
"$zig" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
    -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
    -fPIC -DNAC_NATIVE_FB -c emulator-rt/guest-src/nac_stream_bridge.c -o "$tmp/fb.o"
"$zig" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
    -o "$tmp/nac/libNacStreamBridge.so" "$tmp/fb.o"
# Linux unpacks concatenated initramfs archives in order. Only replace our
# own diagnostic helpers, never unpack or write the SD image.
(cd "$tmp" && printf '%s\n' nac/* | cpio -o -H newc > native.cpio)
gzip -c "$tmp/native.cpio" > "$tmp/native.cpio.gz"
cat "$base" "$tmp/native.cpio.gz" > "$tmp/boot.img"
if [ "${1:-}" = --prepare-only ]; then
    file "$tmp/board.dtb" "$tmp/nac/libNacStreamBridge.so"
    cpio -it < "$tmp/native.cpio"
    exit 0
fi
# Headless smoke runs (tools/native_qemu_smoke.py) use NAC_NATIVE_DISPLAY=none
# plus a QMP socket for screendump; the owner's default stays the Cocoa window.
display=${NAC_NATIVE_DISPLAY:-cocoa}
case $display in cocoa|none) ;; *) echo "Bad NAC_NATIVE_DISPLAY=$display" >&2; exit 2 ;; esac
set --
if [ -n "${NAC_NATIVE_QMP:-}" ]; then
    set -- -qmp "unix:$NAC_NATIVE_QMP,server=on,wait=off"
fi
"$qemu" -M sabrelite -accel tcg,thread=multi -smp 4 -m 1G \
    -device loader,addr=0x02098000,data=0x349,data-len=4 \
    -display "$display" -monitor none -serial stdio -nic none "$@" \
    -kernel "$img/zImage" -dtb "$tmp/board.dtb" -initrd "$tmp/boot.img" \
    -append 'console=ttymxc0,115200 clk_ignore_unused nowatchdog root=/dev/mmcblk3 rootwait rdinit=/nac/native-init.sh' \
    -drive "file=$img/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on" \
    -device sd-card,drive=nacroot,bus=sd-bus -device usb-tablet,bus=usb-bus.3
