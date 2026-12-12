#!/bin/sh
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export NAC_GUEST_ENTRY=rt-start.sh NAC_NATIVE_FB=1 NAC_RT_MODE=hmi
export NAC_RT_COMPOSE=1 NAC_RT_STATUSBAR_SHOW=1 NAC_RT_FAST_BOOT=1
/bin/sh /nac/enter-guest.sh
# Keep PID 1 alive while the display stack runs in the background.
while :; do sleep 3600; done
