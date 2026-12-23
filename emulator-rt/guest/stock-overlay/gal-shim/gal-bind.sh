#!/bin/sh
# gal-bind.sh --- opt-in compositor-scoped software libGAL staging
# (run-native-qemu.sh --stock-os with NAC_STOCK_GAL_SHIM=1).
#
# The separately delivered software shim (nac_gal_soft2d.c, built by
# emulator-rt/guest-src/build_gal_soft2d.sh) is staged at /tmp/nac/libGAL.so
# by the launcher's RAM overlay (stage.sh copies nac-full/helpers to
# /tmp/nac). This unit stages it in /tmp/nac/gal-shim/libGAL.so so ONLY
# wayland.service (via wayland.service.d/zz-gal-shim.conf
# LD_LIBRARY_PATH=/tmp/nac/gal-shim) resolves the 32-symbol 2D shim.
#
# /usr/lib/libGAL.so is intentionally NOT globally bind-mounted: stock Qt5
# Wayland/EGL/GLES clients (HMIInternalApplication, UIFwkMasterProcess,
# HMISystemApplication) import 319 gco* symbols via libEGL/libGLESv2/libVSC
# (297 absent from the 32-symbol 2D shim -> glibc fatal exit status=127).
# RAM-only and reversible; the stock rootfs is never written.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
( : >/dev/console ) 2>/dev/null && exec >/dev/console 2>&1

echo "NAC_GAL_BIND_BEGIN pid=$$"

# Boot-splash milestone (interactive lanes only; absent on headless runs).
# This unit is Before=wayland.service, so this is the "wayland" staging step.
[ -d /run/nac-boot/milestones ] && : > /run/nac-boot/milestones/50-wayland 2>/dev/null

# --- nac-gal2d UIO window ---------------------------------------------------
# The host 2D blitter MMIO page (0x0204c000, see
# tools/patches/qemu-11.1.4-nac-gal2d.patch) has to be mapped by
# wayland.service, which runs as User=graphic with SupplementaryGroups=video
# kmem. /dev/mem is 0640 root:kmem on the stock rootfs, so an O_RDWR open
# there fails with EACCES and the offload never comes up. This unit is
# Before=wayland.service and runs as root, so it loads the uio driver for the
# `generic-uio` DT node tools/native-lcdif.dtsi declares and hands the
# resulting /dev/uioN to group video (0660) - WITHOUT widening /dev/mem for
# every process on the system.
#
# Best effort by construction: an unpatched QEMU, a kernel without the uio
# modules or a DTB without the node all leave us with no device, the preload
# (nac_gal2d_map.c) then falls back to /dev/mem, and libGAL to its software
# loop. Nothing here can fail the boot.
nac_gal2d_uio() {
    rm -f /run/nac-gal2d-uio
    for module in uio uio_pdrv_genirq uio_of_genirq; do
        modprobe "$module" >/dev/null 2>&1
    done
    found=
    for dir in /sys/class/uio/uio*; do
        [ -e "$dir/name" ] || continue
        uio_name=$(cat "$dir/name" 2>/dev/null)
        [ "$uio_name" = "nac_gal2d" ] || continue
        found=${dir##*/}
        break
    done
    if [ -z "$found" ]; then
        echo "NAC_GAL2D_UIO state=absent reason=no-device"
        return 0
    fi
    chown root:video "/dev/$found" 2>/dev/null
    chmod 0660 "/dev/$found" 2>/dev/null
    printf '%s\n' "/dev/$found" > /run/nac-gal2d-uio 2>/dev/null
    echo "NAC_GAL2D_UIO state=ready device=/dev/$found group=video"
}
nac_gal2d_uio

if [ ! -e /tmp/nac/libGAL.so ]; then
    echo "NAC_GAL_BIND state=skipped reason=shim-absent path=/tmp/nac/libGAL.so"
    echo "NAC_GAL_BIND_DONE"
    exit 0
fi

if mkdir -p /tmp/nac/gal-shim && ln -sf /tmp/nac/libGAL.so /tmp/nac/gal-shim/libGAL.so; then
    # wayland.service runs as User=graphic (not root); it must traverse
    # /tmp/nac and read/execute the shim and any preloaded helper.
    chmod 0755 /tmp/nac /tmp/nac/gal-shim 2>/dev/null
    chmod 0755 /tmp/nac/libGAL.so /tmp/nac/libNacGal2dMap.so \
        /tmp/nac/libNacWaylandEgl.so 2>/dev/null
    echo "NAC_GAL_BIND state=scoped shim=/tmp/nac/libGAL.so dir=/tmp/nac/gal-shim"
else
    echo "NAC_GAL_BIND state=FAILED reason=stage rc=$?"
fi

# Stage only the Mesa runtime libraries needed by softpipe/swrast over wl_shm.
# This is intentionally not a copy of /usr/lib/arm-linux-gnueabihf: stock
# libwayland-client/server and libfreetype remain unshadowed, matching Winston
# and stock Qt5. Mesa's C++ and unwind runtimes are included to satisfy LLVM's
# GLIBCXX_3.4.20 requirement; stock rootfs only provides GLIBCXX_3.4.19.
if [ -d /tmp/nac/mesa/lib ] && mkdir -p /tmp/nac-mesa-client; then
    chmod 0755 /tmp/nac-mesa-client 2>/dev/null
    for library in /tmp/nac/mesa/lib/*; do
        [ -e "$library" ] || continue
        case "${library##*/}" in
            libEGL.so*|libGLESv2.so*|libglapi.so*|libgbm.so*|libdrm*.so*|libLLVM-3.8.so*|libstdc++.so*|libgcc_s.so*|libX11-xcb.so*|libX11.so*|libXau.so*|libXdmcp.so*|libxcb*.so*|libxshmfence.so*|libbsd.so*|libedit.so*|libelf*.so*|libexpat.so*|libffi.so*|libsensors.so*|libtinfo.so*|libz.so*)
                ln -sf "$library" /tmp/nac-mesa-client/ 2>/dev/null
                ;;
        esac
    done
    wlegl_state=absent
    if [ -e /tmp/nac/libNacWaylandEgl.so ]; then
        ln -sf /tmp/nac/libNacWaylandEgl.so /tmp/nac-mesa-client/libwayland-egl.so.0 2>/dev/null
        ln -sf /tmp/nac/libNacWaylandEgl.so /tmp/nac-mesa-client/libwayland-egl.so.1 2>/dev/null
        wlegl_state=staged
    fi
    echo "NAC_GAL_BIND mesa_client=/tmp/nac-mesa-client wayland_egl=$wlegl_state"
fi

echo "NAC_GAL_BIND_DONE"
exit 0
