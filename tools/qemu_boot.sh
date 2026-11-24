#!/bin/sh
# Boot the real NAC 44.07.33.32 kernel in QEMU (sabrelite) with a serial shell.
cd "$(dirname "$0")/../firmware/w4-44.07.33.32/emulator" || exit 1
rm -f qin boot1.log
mkfifo qin
qemu-system-arm -M sabrelite -accel tcg,thread=multi -smp 1 -m 1G \
  -device loader,addr=0x02098000,data=0x349,data-len=4 \
  -display none -monitor none -nic none \
  -kernel images/zImage -dtb images/board-headless.dtb -initrd images/earlyaudio-dynamic-emmc.cpio \
  -append 'console=ttymxc0,115200 earlyprintk ignore_loglevel clk_ignore_unused nowatchdog rdinit=/bin/sh' \
  -drive file=images/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on -device sd-card,drive=nacroot,bus=sd-bus \
  -serial stdio < qin > boot1.log 2>&1 &
QPID=$!
exec 3>qin
sleep 80
printf 'echo ===EMU-SHELL===\nuname -a\nid\nhead -3 /etc/passwd\nls /\ncat /proc/cmdline\nls /lib/modules/*/kernel/drivers/usb/serial/\necho ===END===\n' >&3
sleep 30
printf 'poweroff -f\n' >&3
sleep 15
kill $QPID 2>/dev/null
exec 3>&-
echo "QEMU DONE"
grep -n "EMU-SHELL" boot1.log | head -2
tail -60 boot1.log
