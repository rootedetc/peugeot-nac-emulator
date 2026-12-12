#!/bin/sh
# gal-bind.sh --- opt-in software libGAL bind (run-native-qemu.sh --stock-os
# with NAC_STOCK_GAL_SHIM=1).
#
# The separately delivered software shim (nac_gal_soft2d.c, built by
# emulator-rt/guest-src/build_gal_soft2d.sh) is staged at /tmp/nac/libGAL.so
# by the launcher's RAM overlay (stage.sh copies nac-full/helpers to
# /tmp/nac). This unit bind-mounts it over the stock /usr/lib/libGAL.so so
# the SHIPPED winston + libwlxs-viv-output.so keep loading "libGAL.so" by
# name while every gco* call lands in the software implementation
# (winston-fbdev-design-2026-12-12.md option B). The mount is RAM-only and
# reversible (umount /usr/lib/libGAL.so); the stock file on the rootfs is
# never opened for writing. Without a staged shim this unit reports and
# exits 0 so stub-only boots stay clean.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
exec >/dev/console 2>&1

echo "NAC_GAL_BIND_BEGIN pid=$$"

if [ ! -e /tmp/nac/libGAL.so ]; then
    echo "NAC_GAL_BIND state=skipped reason=shim-absent path=/tmp/nac/libGAL.so"
    echo "NAC_GAL_BIND_DONE"
    exit 0
fi
if [ ! -e /usr/lib/libGAL.so ]; then
    echo "NAC_GAL_BIND state=FAILED reason=stock-lib-absent path=/usr/lib/libGAL.so"
    echo "NAC_GAL_BIND_DONE"
    exit 0
fi

if grep -q " /usr/lib/libGAL.so " /proc/mounts 2>/dev/null; then
    echo "NAC_GAL_BIND state=already path=/usr/lib/libGAL.so"
elif mount --bind /tmp/nac/libGAL.so /usr/lib/libGAL.so; then
    echo "NAC_GAL_BIND state=bound shim=/tmp/nac/libGAL.so path=/usr/lib/libGAL.so"
else
    echo "NAC_GAL_BIND state=FAILED reason=mount rc=$?"
fi

echo "NAC_GAL_BIND_DONE"
exit 0
