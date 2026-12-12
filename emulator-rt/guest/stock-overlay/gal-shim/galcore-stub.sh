#!/bin/sh
# galcore-stub.sh --- opt-in /dev/galcore stub for the stock wayland lane
# (run-native-qemu.sh --stock-os with NAC_STOCK_GALCORE_STUB=1; the software
# libGAL shim lane, NAC_STOCK_GAL_SHIM=1, includes this unit automatically).
#
# Why: the stock wayland.service drop-in (wayland-patch.conf) polls
# /dev/galcore for 50 iterations and the shipped libwlxs-viv-output.so opens
# the path itself, so any unmodified-wayland lane needs /dev/galcore to EXIST
# as an openable path (notes/re/winston-fbdev-design-2026-12-12.md §2.1/§4.3).
# Under QEMU there is no Vivante GPU, so provide the null-device clone
# (char 1:3): open/close succeed, read gives EOF, write discards, ioctl
# returns ENOTTY. That is correct while every galcore client runs against the
# software libGAL shim, and DispMgrDaemon/SurfaceManager import nothing from
# galcore at all (design note §2.5). QEMU-lane-only measure: NEVER on real
# hardware. RAM-only and reversible: the node lives on devtmpfs and the whole
# boot runs with snapshot=on; remove the node or drop the flag and the stock
# behaviour is back.
#
# This script runs as a systemd oneshot in the stock lane (post switch_root,
# full rootfs busybox). It only writes to /dev (devtmpfs) and reports to the
# serial console.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
exec >/dev/console 2>&1

echo "NAC_GALCORE_STUB_BEGIN pid=$$"

if [ -e /dev/galcore ]; then
    echo "NAC_GALCORE_STUB_NODE state=already path=/dev/galcore"
else
    if mknod /dev/galcore c 1 3 2>/dev/null; then
        # Same ownership the stock wayland-patch.conf ExecStartPre grants:
        # chown root:video + g+rw on /dev/galcore (and /dev/fb0, which mxsfb
        # already created on this lane).
        chown root:video /dev/galcore 2>/dev/null
        chmod g+rw /dev/galcore 2>/dev/null
        echo "NAC_GALCORE_STUB_NODE state=created major=1 minor=3 mode=0660"
    else
        echo "NAC_GALCORE_STUB_NODE state=FAILED reason=mknod"
    fi
fi

ls -l /dev/galcore 2>/dev/null
echo "NAC_GALCORE_STUB_DONE"
exit 0
