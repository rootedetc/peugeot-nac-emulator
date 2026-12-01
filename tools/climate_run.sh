#!/bin/sh
# f3-climate-b4 lane runner: one QEMU at a time through tools/qemu_gate.sh,
# pinned to NAC_QEMU_SLOT_PREF=3, with a labelled boot retry for the B8 host
# state (master never owns org.ovip.uifwk on ~1 in 3 boots). A no-master boot
# is a no-claim, not a result: every attempt keeps its own evidence directory
# and the retry only happens when the previous attempt produced no verdict
# (no NAC_TILE_CLIMATE_REPORT and no NAC_TILE_APP_SHOW).
#
# Usage: sh tools/climate_run.sh <evidence-dir> [secs]
set -eu
OUT=${1:?evidence dir}
SECS=${2:-900}
export NAC_QEMU_SLOTS=3
export NAC_QEMU_SLOT_PREF=3
export NAC_RT_STREAM_PARK=0
export NAC_RT_SMP=1

attempt=1
max=3
while [ "$attempt" -le "$max" ]; do
    dir=$OUT
    [ "$attempt" -gt 1 ] && dir="$OUT-attempt$attempt"
    echo "CLIMATE_LANE attempt=$attempt/$max slot_pref=$NAC_QEMU_SLOT_PREF out=$dir"
    set +e
    sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
        --out "$dir" --secs "$SECS" --luc-unit ovip-sys-veh-climate \
        --probe-mode none
    rc=$?
    set -e
    echo "CLIMATE_LANE attempt=$attempt rc=$rc out=$dir"
    # A real verdict stops the loop; anything else is a labelled no-claim that
    # may retry once more (bounded by $max).
    if [ -f "$dir/console-exit.log" ] &&
       grep -qE 'NAC_TILE_CLIMATE_REPORT|NAC_TILE_APP_SHOW' \
            "$dir/console-exit.log"; then
        echo "CLIMATE_LANE verdict_reached attempt=$attempt"
        exit 0
    fi
    attempt=$((attempt + 1))
    sleep 20
done
echo "CLIMATE_LANE exhausted attempts=$max rc=$rc"
exit "$rc"
