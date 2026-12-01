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

# The boot card lives at emulator-rt/images/rootfs-sd.img (qemu_rt3.py) and is
# a gitignored symlink to the firmware image qemu_prep.py writes. Missing => QEMU
# silently creates an empty 0-byte card and the guest dies at
# "mounting /dev/mmcblk3 on /mnt/root failed" (run1 attempts 2 and 3). Refuse to
# boot that lane at all: read-only checks, no guest contact.
SD=emulator-rt/images/rootfs-sd.img
[ -f "$SD" ] || { echo "CLIMATE_LANE BLOCKED: $SD missing (symlink to" \
    "firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img); nothing booted" >&2
    exit 2; }
sd_size=$(wc -c <"$SD" | tr -d ' ')
if [ "$sd_size" -lt 1000000000 ]; then
    echo "CLIMATE_LANE BLOCKED: $SD is $sd_size bytes (suspiciously small;" \
        "the firmware card is 1 GiB); nothing booted" >&2
    exit 2
fi
echo "CLIMATE_LANE card=$SD size=$sd_size"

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
