#!/bin/sh
# Bounded observations only. An absent mount is distinct from an empty directory.
#
# The run is truncated whenever the operator timeout ends QEMU before the last
# sample (the 2026-12-18 slot-2 lane stopped after three of four samples), so the
# loop's normal end must be observable on its own: a reader that only counts
# VCAR_BEGIN blocks cannot tell "still sampling" from "killed during sample 3".
# VCAR_AUDIT_DONE samples=N is that terminal marker and is checked offline by
# tools/vcar_console_witness.py.
samples=0
for delay in 10 30 60 90; do
    sleep "$delay"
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
