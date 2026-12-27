#!/bin/sh
# init.sh --- S0 fallback: the firmware's own initramfs script, plus catch-up.
#
# NOT the default /init of rt-stock.cpio.gz (that is ./init, the one-liner).
# tools/rt_stock_witness.py installs this file as /nac-stock/init ONLY if a
# boot states that the plain one-liner was ineffective (no
# NAC_STOCK_INITRD_ENTRY marker while the firmware init ran, i.e. /init was not
# ours). Never installed by default: the firmware path is the verified one
# (boot-full.log and the QEMU console log both pass through /sbin/init ->
# /usr/bin/early-init -> /bin/systemd).
#
# SAFE BY CONSTRUCTION: mount nothing, overlay nothing, change no boot
# argument, write no rootfs file. It starts the sidecar on the SAME console and
# then execs the firmware's own /sbin/init (byte-for-byte), so the hand-off to
# systemd happens exactly as on the device and early-init still sees itself as
# PID 1.
#
# The single-line `echo ... > /dev/kmsg` is the only kernel-visible side effect;
# the stock init uses the same shape (`echo ... > /mnt/root/dev/kmsg`). If /dev
# is not populated yet the redirection fails, the message is lost and nothing
# breaks -- the sidecar also waits on `dmesg`, not on this marker.
echo "NAC_STOCK_INITRD_ENTRY init=init.sh pid=$$" >/dev/kmsg 2>/dev/null
echo NAC_STOCK_INITRD_SHELL_START

if [ -r /nac-stock/stock-sidecar.sh ]; then
    NAC_STOCK_RESUME=0 sh /nac-stock/stock-sidecar.sh &
    echo "NAC_STOCK_SIDECAR_SPAWNED pid=$!"
fi
# exec (not fork) so the stock early-init can still find itself as PID 1 and
# hand over to /bin/systemd; the sidecar above keeps the console's other end.
echo "NAC_STOCK_INIT_EXEC /sbin/init"
exec /sbin/init
