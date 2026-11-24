#!/bin/sh
# Automated end-to-end witness for the factory HMI carousel under QEMU:
# boots the real firmware HMI in diagnostic chroot, opens the stock
# MenuPopup_GeneralMenuLogic carousel, clicks three stock tiles with
# mouse-as-touch, and prints a PASS/FAIL verdict with evidence PPMs.
#
# Geometry: WHD 1920x720 by default (like ./run-emu.sh). The witness computes
# tile coordinates from the received frame size, so it also works at SD:
#   ./run-carousel-test.sh            # WHD 1920x720
#   NAC_RT_W=800 NAC_RT_H=480 ./run-carousel-test.sh   # SD diagnostic
# Viewer scale defaults to 2 (readable on screen, frame evidence is unscaled).
# See notes/REALTIME-EMU.md; interactive launch is run-emu.sh.
set -eu
cd -- "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
# Regression for the non-interactive stock-activation path: NAC_RT_PAYLOAD_MENU
# and NAC_RT_NAVIGATE must stay unset here (the bridge is then byte-for-byte
# the pre-navigation behaviour).
export NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1 \
       NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1
export NAC_RT_SCREEN_DEBUG="${NAC_RT_SCREEN_DEBUG:-1}"
export NAC_RT_W="${NAC_RT_W:-1920}" NAC_RT_H="${NAC_RT_H:-720}"
exec /usr/bin/python3 -u tools/rt_click_witness.py "$@"
