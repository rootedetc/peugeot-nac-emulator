#!/bin/sh
# OPT-IN S3 witness: the supervised HMI-restart lane (NAC_RT_PAYLOAD_RESTART=1).
#
#   ./run-restart-test.sh     # expect "RESTART WITNESS PASS", exit 0
#
# This lane builds/uses the DIAGNOSTIC bridge (payload page); the 1:1 bridge
# has that drawing compiled out. See tools/require_diag_bridge.sh.
#
# Boots the emulator with the restart lane enabled, applies the AA fullscreen
# research candidate, requests one restart from the payload page, and requires
# the request marker, the supervised relaunch, a SECOND stream connection and a
# usable payload page afterwards, then reverts. It is opt-in on purpose: if it
# fails, the lane stays off for everyone else (run-emu.sh never sets the flag).
#
# The HMI is restarted by its own supervisor only; nothing here reboots, remounts
# the rootfs or writes storage. EMU-ONLY: vehicle_tested=false, installable=false.
set -eu
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
export NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1 \
       NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 NAC_RT_PAYLOAD_MENU=1
export NAC_RT_PAYLOAD_RESTART=1
# Navigation stays off unless the caller asks for it; the relaunched HMI is then
# also checked for working native navigation.
export NAC_RT_SCREEN_DEBUG="${NAC_RT_SCREEN_DEBUG:-1}"
export NAC_RT_W="${NAC_RT_W:-1920}" NAC_RT_H="${NAC_RT_H:-720}"

/usr/bin/python3 tools/stage_aa_candidate.py --check >/dev/null 2>&1 || \
    /usr/bin/python3 tools/stage_aa_candidate.py
NAC_RT_MINIMAL=1 NAC_BRIDGE_DIAG_MENU=1 /usr/bin/python3 tools/prepare_rt.py
. tools/require_diag_bridge.sh
exec /usr/bin/python3 -u tools/restart_witness.py "$@"
