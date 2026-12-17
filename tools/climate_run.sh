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

# The boot card is firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img --
# the exact path tools/qemu_rt3.py opens (ROOTFS_SD = IMG / 'rootfs-sd.img',
# IMG = firmware/w4-44.07.33.32/emulator/images). qemu_rt3 resolves that tree
# through NAC_ASSETS first (tools/firmware_assets.py), so this guard must too:
# in a secondary worktree without its own card it stats the same file QEMU
# would open, not a missing worktree-relative one. Missing => QEMU silently
# creates an empty 0-byte card and the guest dies at "mounting /dev/mmcblk3 on
# /mnt/root failed" (run1 attempts 2 and 3). Refuse to boot that lane at all:
# read-only checks, no guest contact.
SD=${NAC_ASSETS:-.}/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
[ -f "$SD" ] || { echo "CLIMATE_LANE BLOCKED: $SD missing; nothing booted" >&2
    exit 2; }
sd_size=$(wc -c <"$SD" | tr -d ' ')
if [ "$sd_size" -lt 1000000000 ]; then
    echo "CLIMATE_LANE BLOCKED: $SD is $sd_size bytes (suspiciously small;" \
        "the firmware card is 1 GiB); nothing booted" >&2
    exit 2
fi
echo "CLIMATE_LANE card=$SD size=$sd_size"

attempt=1
max=${CLIMATE_BOOT_RETRIES:-3}; max=$((max + 1))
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
    # may retry (bounded by $max). 2026-12-01: the B8 master stall hits roughly
    # every second boot and wastes the whole slot before any climate code runs,
    # so the default is 3 retries (main af36db5) and a stall is named from the
    # master guard's own line rather than inferred.
    if [ -f "$dir/console-exit.log" ] &&
       grep -qE 'NAC_TILE_CLIMATE_REPORT|NAC_TILE_APP_SHOW' \
            "$dir/console-exit.log"; then
        echo "CLIMATE_LANE verdict_reached attempt=$attempt"
        exit 0
    fi
    reason=unknown
    if [ -f "$dir/console-exit.log" ] &&
       grep -qE 'NAC_MASTER_WAIT owned=0' "$dir/console-exit.log"; then
        reason=no_master
    elif [ -f "$dir/console-exit.log" ] &&
         grep -qE 'mmcblk3 on /mnt/root failed|no valid journal' \
              "$dir/console-exit.log"; then
        reason=rootfs_image
    fi
    echo "CLIMATE_LANE no_claim attempt=$attempt reason=$reason"
    attempt=$((attempt + 1))
    sleep 20
done
echo "CLIMATE_LANE exhausted attempts=$max rc=$rc"
exit "$rc"
