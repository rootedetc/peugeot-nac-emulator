#!/bin/sh
# Bounded observations only. An absent mount is distinct from an empty directory.
#
# The offsets 10 30 60 90 are sample times measured from this script's start, not
# sleeps to add up. `for delay in 10 30 60 90; sleep "$delay"` waited
# 10+30+60+90 = 190 s and put the fourth sample at guest uptime ~235 s, past the
# operator timeout: the 2026-12-18 slot-2 lane printed samples at uptime
# 55/86/146 and was killed during sample 4. Each sample now waits only until its
# own deadline, so the loop needs 90 s of wall time and a slow sample body
# (systemctl early in boot) cannot push the rest of the schedule out.
#
# The run is still truncated whenever the operator timeout ends QEMU before the
# last sample, so the loop's normal end must be observable on its own: a reader
# that only counts VCAR_BEGIN blocks cannot tell "still sampling" from "killed
# during sample 3". VCAR_AUDIT_DONE samples=N is that terminal marker, is printed
# only when the loop really ended, and is checked offline by
# tools/vcar_console_witness.py.
samples=0
start_uptime=$(cut -d' ' -f1 /proc/uptime 2>/dev/null)

# wait_until <offset-seconds-from-start> -- sleep only the time still left until
# that offset, rounded up, so a sample never runs before its deadline even when
# /proc/uptime has two decimals. Falls back to a plain sleep without /proc/uptime.
wait_until() {
    _offset=$1
    if [ -n "$start_uptime" ]; then
        _now=$(cut -d' ' -f1 /proc/uptime 2>/dev/null)
        if [ -n "$_now" ]; then
            _remaining=$(awk -v start="$start_uptime" -v offset="$_offset" \
                             -v now="$_now" \
                'BEGIN {r = start + offset - now; if (r < 0) r = 0;
                        n = int(r); if (n < r) n += 1; printf "%d", n}')
            if [ -n "$_remaining" ] && [ "$_remaining" -gt 0 ]; then
                sleep "$_remaining"
            fi
            return 0
        fi
    fi
    sleep "$_offset"
}

echo "VCAR_AUDIT_START uptime=$start_uptime offsets=10,30,60,90"
for offset in 10 30 60 90; do
    wait_until "$offset"
    echo "VCAR_BEGIN epoch=$(date +%s) uptime=$(cut -d' ' -f1 /proc/uptime)"
    for path in /Data/mnt-wt /media/nav/map; do
        awk -v p="$path" '$2 == p {print "VCAR_MOUNT",p,$3,$4; found=1}
            END {if (!found) print "VCAR_MOUNT",p,"absent"}' /proc/mounts
    done
    for node in /dev/vuc_can /dev/fb0; do
        if [ -c "$node" ]; then echo "VCAR_DEVICE $node present"
        else echo "VCAR_DEVICE $node missing"; fi
    done
    systemctl --no-pager --no-legend --failed list-units
    echo "VCAR_END rc=$?"
    samples=$((samples + 1))
done
echo "VCAR_AUDIT_DONE samples=$samples"
