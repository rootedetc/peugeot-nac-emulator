#!/bin/sh
# Automated WHD (1920x720) witness -- the default geometry. Boots the real
# firmware HMI, verifies the 1920x720 pbuffer + QScreen geometry, the genuine
# factory carousel at 1920x720, the scaled SETTINGS / PATCHES & PAYLOADS page
# (tile click -> payload toggle -> BACK), and reports the WHD sidebar columns.
#
#   ./run-whd-test.sh                 # expect "WHD WITNESS PASS", exit 0
#
# Evidence: /tmp/nac-whd-{carousel,settings,toggled,back}.ppm and
# /tmp/nac-whd-live.ppm. Prints "WHD WITNESS NOTE: ..." when the sidebar
# columns are not proven to come from factory status bars.
# Requires the diagnostic bridge: NAC_RT_MINIMAL=1 NAC_BRIDGE_DIAG_MENU=1 python3 tools/prepare_rt.py
# See notes/REALTIME-EMU.md.
set -eu
cd -- "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
. tools/require_diag_bridge.sh
# Navigation stays off here (the witness drives the payload page only); the
# WHD + navigation combination is covered by ./run-nav-test.sh.
export NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1 \
       NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 NAC_RT_PAYLOAD_MENU=1
export NAC_RT_SCREEN_DEBUG="${NAC_RT_SCREEN_DEBUG:-1}"
# This witness is WHD by definition; it refuses any other geometry.
export NAC_RT_W="${NAC_RT_W:-1920}" NAC_RT_H="${NAC_RT_H:-720}"
if [ "$NAC_RT_W" != 1920 ] || [ "$NAC_RT_H" != 720 ]; then
    echo "NAC_RT_W/H must stay 1920x720 for the WHD witness (got ${NAC_RT_W}x${NAC_RT_H})" >&2
    exit 2
fi
exec /usr/bin/python3 -u tools/whd_witness.py "$@"
