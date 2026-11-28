#!/bin/sh
# Automated witness for NATIVE carousel tile navigation (NAC_RT_NAVIGATE=1).
#
# Boots the real firmware HMI, waits for the factory MenuPopup_GeneralMenuLogic
# carousel, clicks the Media / Navigation / Phone tiles (paced clicks through the
# same ViewerServer.queue_input path a host mouse click takes) and requires the
# stock navigation to run on the Qt GUI thread:
#   NAC_MENU_NAV_REQUEST -> NAC_MENU_NAV_DELIVER -> NAC_MENU_NAV_RESULT ok=1
#   -> NAC_HMI_TRACE activate tile=N -> QTimer/activation evidence and/or a
#      growing CCarouselHandler::applicationChanged counter.
# The bottom-left tile must still open SETTINGS / PATCHES & PAYLOADS, a payload
# row must still apply, BACK must return, and navigation must still work
# afterwards. PASS prints "NAV WITNESS PASS" and exits 0. TCG is slow: up to
# 30 s per click, 900 s for the whole run.
#
# Geometry: WHD 1920x720 by default; every click comes from the received frame
# size, so the SD diagnostic works too:
#   ./run-nav-test.sh                              # WHD 1920x720
#   NAC_RT_W=800 NAC_RT_H=480 ./run-nav-test.sh    # SD
# Evidence: /tmp/nac-nav-{carousel,menu,toggled,back}.ppm + the run console log.
# Requires the diagnostic bridge: NAC_RT_MINIMAL=1 NAC_BRIDGE_DIAG_MENU=1 python3 tools/prepare_rt.py
# See notes/NAV-PAYLOADS-EMU.md.
set -eu
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
. tools/require_diag_bridge.sh
export NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1 \
       NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 NAC_RT_PAYLOAD_MENU=1
export NAC_RT_NAVIGATE=1
export NAC_RT_NAV_TICK_MS="${NAC_RT_NAV_TICK_MS:-60}"
export NAC_RT_NAV_TTL_MS="${NAC_RT_NAV_TTL_MS:-1500}"
export NAC_RT_SCREEN_DEBUG="${NAC_RT_SCREEN_DEBUG:-1}"
export NAC_RT_W="${NAC_RT_W:-1920}" NAC_RT_H="${NAC_RT_H:-720}"
exec /usr/bin/python3 -u tools/nav_witness.py "$@"
