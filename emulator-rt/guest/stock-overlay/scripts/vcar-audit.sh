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
waited_offset=0
start_uptime=$(cut -d' ' -f1 /proc/uptime 2>/dev/null)

# wait_until <offset-seconds-from-start> -- sleep only the time still left until
# that offset, rounded up, so a sample never runs before its deadline even when
# /proc/uptime has two decimals. Without a readable clock it sleeps the delta
# from the previous deadline, not the raw offset: summing the offsets is exactly
# the 190 s schedule this loop must not have.
wait_until() {
    _offset=$1
    _remaining=""
    if [ -n "$start_uptime" ]; then
        _now=$(cut -d' ' -f1 /proc/uptime 2>/dev/null)
        if [ -n "$_now" ]; then
            _remaining=$(awk -v start="$start_uptime" -v offset="$_offset" \
                             -v now="$_now" \
                'BEGIN {r = start + offset - now; if (r < 0) r = 0;
                        n = int(r); if (n < r) n += 1; printf "%d", n}')
        fi
    fi
    if [ -z "$_remaining" ]; then
        _remaining=$((_offset - waited_offset))
    fi
    if [ "$_remaining" -gt 0 ]; then
        sleep "$_remaining"
    fi
    waited_offset=$_offset
}

echo "VCAR_AUDIT_START uptime=${start_uptime:-none} clock=$([ -n "$start_uptime" ] && echo uptime || echo delta) offsets=10,30,60,90"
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
    # `systemctl --failed` exits non-zero when the bus is not up yet (the first
    # sample is 10 s after this unit starts), so its status is not the sample's
    # status: every sample in the recorded slot-2 log ended `rc=1` even though
    # the body ran. Report the query separately and end the completed sample 0.
    # The call is bounded because an early-boot D-Bus stall would otherwise hold
    # the loop and push the later samples past the operator timeout -- the same
    # truncation the offsets above exist to prevent.
    if command -v timeout >/dev/null 2>&1; then
        failed=$(timeout "${VCAR_AUDIT_UNIT_TIMEOUT_S:-20}" \
            systemctl --no-pager --no-legend --failed list-units 2>/dev/null)
    else
        failed=$(systemctl --no-pager --no-legend --failed list-units 2>/dev/null)
    fi
    units_rc=$?
    # A single conservative `%s` count: the gauge is only printed when the loop
    # itself ends, so one inline awk per sample is not worth the fork gamble.
    units_failed=$(printf '%s\n' "$failed" | awk 'NF {n++} END {print n + 0}')
    if [ -n "$failed" ]; then
        printf '%s\n' "$failed"
    fi
    echo "VCAR_UNITS rc=$units_rc failed=$units_failed"
    echo "VCAR_END rc=0"
    samples=$((samples + 1))
done
echo "VCAR_AUDIT_DONE samples=$samples"
