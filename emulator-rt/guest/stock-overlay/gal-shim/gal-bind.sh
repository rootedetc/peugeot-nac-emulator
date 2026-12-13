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
exec >/dev/console 2>&1

echo "NAC_GAL_BIND_BEGIN pid=$$"

if [ ! -e /tmp/nac/libGAL.so ]; then
    echo "NAC_GAL_BIND state=skipped reason=shim-absent path=/tmp/nac/libGAL.so"
    echo "NAC_GAL_BIND_DONE"
    exit 0
fi

if mkdir -p /tmp/nac/gal-shim && ln -sf /tmp/nac/libGAL.so /tmp/nac/gal-shim/libGAL.so; then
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
