#!/bin/sh
# Automated witness for the EMU-ONLY payload lane, including the real AA
# fullscreen research candidate:
#   real firmware boot (WHD 1920x720) -> Settings/PATCHES & PAYLOADS page ->
#   row 8 "AA REAL CANDIDATE *EMU ONLY" apply (single-file bind of the
#   byte-reproducible revision-3 candidate + plan cfg) -> in-guest verification
#   -> revert -> stock sha restored -> BACK.
#
#   ./run-payload-test.sh                 # real candidate lane (default)
#   ./run-payload-test.sh --variant stock # the pre-existing aa-fullscreen row
#   NAC_RT_W=800 NAC_RT_H=480 ./run-payload-test.sh   # SD diagnostic
#
# The research candidate is staged on the host first (tools/stage_aa_candidate.py,
# write only under emulator-rt/build/aa-candidate); the guest only ever sees
# RAM/tmpfs copies and a single-file bind mount. Nothing about a vehicle is
# claimed: vehicle_tested=false, installable=false.
#
# The HMI must NOT restart in this lane: the restart lane is opt-in and lives
# in ./run-restart-test.sh (NAC_RT_PAYLOAD_RESTART=1).
#
# This lane builds/uses the DIAGNOSTIC bridge (payload page); the 1:1 bridge
# has that drawing compiled out. See tools/require_diag_bridge.sh.
#
# Evidence: /tmp/nac-payload-{carousel,menu,applied,reverted}.ppm and the run
# console log. TCG is slow: 900 s deadline in the witness.
set -eu
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
export NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1 \
       NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 NAC_RT_PAYLOAD_MENU=1
export NAC_RT_SCREEN_DEBUG="${NAC_RT_SCREEN_DEBUG:-1}"
export NAC_RT_W="${NAC_RT_W:-1920}" NAC_RT_H="${NAC_RT_H:-720}"
# This witness asserts the HMI does NOT restart: never opt into the lane here.
unset NAC_RT_PAYLOAD_RESTART

# 1. Host staging (idempotent; never overwrites a previous candidate revision).
/usr/bin/python3 tools/stage_aa_candidate.py --check >/dev/null 2>&1 || \
    /usr/bin/python3 tools/stage_aa_candidate.py
# 2. Pack the payload for the boot (prepare_rt.py copies the verified bundle);
#    run_visible_emu also calls it, this makes failures visible early.
NAC_RT_MINIMAL=1 NAC_BRIDGE_DIAG_MENU=1 /usr/bin/python3 tools/prepare_rt.py
. tools/require_diag_bridge.sh
exec /usr/bin/python3 -u tools/payload_witness.py "$@"
