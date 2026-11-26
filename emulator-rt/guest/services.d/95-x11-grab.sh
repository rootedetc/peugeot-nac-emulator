#!/bin/sh
# 95-x11-grab.sh - opt-in Xvfb root-window capture (diagnostic only).
# The minimalegl status-bar windows share one EGL surface, so the bridge cannot
# see their pixels; this helper asks the X server for the composed root image.
# It only reads the framebuffer and writes /tmp/nac-x11.rgb.
[ "${NAC_RT_X11_GRAB:-0}" = "1" ] || return 0
[ -e /tmp/nac/libNacX11Grab.so ] || { echo NAC_X11_GRAB_MISSING; return 0; }
(
    LD_PRELOAD=/tmp/nac/libNacX11Grab.so LD_LIBRARY_PATH=/tmp/nac/mesa/lib DISPLAY=:0 \
    NAC_RT_X11_GRAB_DELAY=${NAC_RT_X11_GRAB_DELAY:-75} \
    NAC_RT_W=${NAC_RT_W:-1920} NAC_RT_H=${NAC_RT_H:-720} \
    /bin/busybox true &
)
echo "NAC_X11_GRAB_STARTED delay=${NAC_RT_X11_GRAB_DELAY:-75}s"
