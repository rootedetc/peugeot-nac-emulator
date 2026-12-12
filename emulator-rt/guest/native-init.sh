#!/bin/sh
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export NAC_GUEST_ENTRY=rt-start.sh NAC_NATIVE_FB=1 NAC_RT_MODE=hmi
export NAC_RT_COMPOSE=1 NAC_RT_STATUSBAR_SHOW=1 NAC_RT_FAST_BOOT=1
# Every capture hook in libNacStreamBridge's trace header (nac_hmi_trace.h) is
# gated on NAC_RT_TRACE_HMI=1: without it hmi_last_rendered stays NULL, the
# compositor never stores a surface (comp_surface_count=0) and /dev/fb0 stays
# black even though NAC_NATIVE_FB_FRAME fires. Derive the combined-lane trio
# exactly like run-real.sh:298-302 (status bar on -> trace + reparent + shared
# layout), then hand the guest a reparent=0-safe environment (the reparent
# helper checks presence, never the value).
export NAC_RT_TRACE_HMI="${NAC_RT_TRACE_HMI:-$NAC_RT_STATUSBAR_SHOW}"
export NAC_RT_STATUSBAR_REPARENT="${NAC_RT_STATUSBAR_REPARENT:-$NAC_RT_STATUSBAR_SHOW}"
export NAC_RT_STATUSBAR_SHARED_LAYOUT="${NAC_RT_STATUSBAR_SHARED_LAYOUT:-$NAC_RT_STATUSBAR_REPARENT}"
# The bridge's reparent helper checks presence, even for the string "0".
if [ "$NAC_RT_STATUSBAR_REPARENT" = 0 ]; then unset NAC_RT_STATUSBAR_REPARENT; fi
/bin/sh /nac/enter-guest.sh
# Keep PID 1 alive while the display stack runs in the background.
while :; do sleep 3600; done
