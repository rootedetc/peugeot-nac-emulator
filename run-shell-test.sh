#!/bin/sh
# Automated witness for the WHD shell mode (NAC_RT_WHDSHELL=1).
# Requires the diagnostic bridge: NAC_RT_MINIMAL=1 NAC_BRIDGE_DIAG_MENU=1 python3 tools/prepare_rt.py
#
# Boots the real firmware HMI and drives paced NACI clicks through the same
# ViewerServer path a host mouse click takes. In WHD shell mode the bridge
# composites the genuine factory carousel into a real 1920x720 WHD frame:
#   frame=1920x720, content=1280x720 at origin=(320,0), emulator-painted 320 px
#   sidebars at x<320 and x>=1600.
# The witness requires the console marker
#   NAC_RT_WHDSHELL=1 frame=1920x720 content=1280x720 origin=320,0 ...
# plus NAC_HMI_TRACE carousel_capture_window, a 1920x720 frame whose left/right
# sampled sidebar strips are both non-black, then clicks the music / phone /
# navigation / applications / vehicle carousel tiles. Each tile must open a
# visible in-guest page and log
#   NAC_MENU_APP id=<id> open=1 page=<n>      (page = tile index 0,1,2,3,5)
# its page BACK must log
#   NAC_MENU_APP_BACK id=<id>
# and the composited carousel must come back before the next tile.
# Finally the bottom-left Climate tile must still open the payload page
# (NAC_MENU_OPEN), row 1 must still run the guest script
#   NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0
# and BACK must return (NAC_MENU_BACK).
# PASS prints "SHELL WITNESS PASS" and exits 0; FAIL prints
# "SHELL WITNESS FAIL: <reason>" and exits 1. TCG is slow: up to 30 s per click
# (NAC_WITNESS_APP_WAIT, seconds), 900 s for the whole run.
#
# Geometry: WHD 1920x720 by default. The shell composite is a WHD-only layout
# (at SD 800x480 the content is the whole frame and no sidebars are drawn), so
# the witness requires a 1920x720 frame; NAC_RT_W/NAC_RT_H stay overridable for
# diagnostics only. Every click is authored in SD 800x480 space and mapped onto
# the factory content rectangle (WHD: x=320+sx*1280/800, y=sy*720/480).
#
# Evidence: /tmp/nac-shell-{carousel,music,phone,navigation,applications,
# vehicle,payload,back}.ppm + the viewer snapshot /tmp/nac-shell-live.ppm and
# the run's console.log. See notes/NAV-PAYLOADS-EMU.md section 11.
set -eu
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
. tools/require_diag_bridge.sh
# Interactive HMI + stock carousel + native tile navigation + the new shell
# composite. NAC_RT_NAVIGATE=1 is what makes a tile click publish the stock
# activation request; NAC_RT_WHDSHELL=1 turns on the 1920x720 shell frame.
export NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1 \
       NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 \
       NAC_RT_PAYLOAD_MENU=1 NAC_RT_NAVIGATE=1 NAC_RT_WHDSHELL=1
export NAC_RT_SCREEN_DEBUG="${NAC_RT_SCREEN_DEBUG:-1}"
export NAC_RT_W="${NAC_RT_W:-1920}" NAC_RT_H="${NAC_RT_H:-720}"
exec /usr/bin/python3 -u tools/shell_witness.py "$@"
