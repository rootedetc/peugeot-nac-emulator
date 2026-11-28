#!/bin/sh
# Automated end-to-end witness: real firmware boot -> mouse-as-touch ->
# Settings / Patches & Payloads page (apply a payload in the guest) -> BACK.
# Prints "MENU WITNESS PASS" (exit 0) or "WITNESS FAIL" (exit 1).
# Requires the diagnostic bridge: NAC_RT_MINIMAL=1 NAC_BRIDGE_DIAG_MENU=1 python3 tools/prepare_rt.py
#
# Geometry: WHD 1920x720 by default (like ./run-emu.sh). Every coordinate is
# derived from the received frame size, so the SD diagnostic still works:
#   ./run-menu-test.sh                                 # WHD 1920x720
#   NAC_RT_W=800 NAC_RT_H=480 ./run-menu-test.sh       # SD
set -eu
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
. tools/require_diag_bridge.sh
# NAC_RT_NAVIGATE is deliberately left at the caller's value (usually unset):
# this witness covers the payload page, and with navigation off the bridge
# behaves exactly as before. Nav coverage lives in ./run-nav-test.sh.
export NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1 \
       NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 NAC_RT_PAYLOAD_MENU=1
export NAC_RT_SCREEN_DEBUG="${NAC_RT_SCREEN_DEBUG:-1}"
export NAC_RT_W="${NAC_RT_W:-1920}" NAC_RT_H="${NAC_RT_H:-720}"
exec /usr/bin/python3 -u tools/menu_witness.py "$@"
