#!/bin/sh
# app-watch.sh --- sample the stock HMI app process to the serial console.
#
# Opt-in diagnostic for slow TCG hosts: prints the HMIInternalApplication
# pid, scheduling state, CPU time and wchan every sample interval so the
# host can tell "app is crunching (utime grows)" from "app is blocked
# (wchan=poll/futex)" before any startup watchdog aborts it. Read-only:
# no stock file, unit or process is touched. Enabled only when the image
# is built with NAC_FULLOS_APP_WATCH=1 (tools/stock_full_boot.py).
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

exec >/dev/console 2>&1

interval=${NAC_FULLOS_APP_WATCH_SECS_INTERVAL:-30}
budget=${NAC_FULLOS_APP_WATCH_BUDGET:-7200}

echo "NAC_FULLOS_APP_WATCH_BEGIN interval=${interval}s budget=${budget}s"

app_pid() {
    for d in /proc/[0-9]*; do
        c=$(cat "$d/comm" 2>/dev/null)
        case "$c" in
            HMIInternalAppl*) echo "${d#/proc/}"; return 0 ;;
        esac
    done
    return 1
}

misses=0
elapsed=0
while [ "$elapsed" -lt "$budget" ]; do
    pid=$(app_pid)
    if [ -z "${pid:-}" ]; then
        misses=$((misses + 1))
        echo "NAC_FULLOS_APP_WATCH t=${elapsed}s pid=none misses=$misses"
        [ "$misses" -ge 4 ] && break
    else
        misses=0
        stat=$(cat /proc/$pid/stat 2>/dev/null)
        state=$(echo "$stat" | awk '{print $3}')
        utime=$(echo "$stat" | awk '{print $14}')
        stime=$(echo "$stat" | awk '{print $15}')
        threads=$(echo "$stat" | awk '{print $20}')
        wchan=$(cat /proc/$pid/wchan 2>/dev/null)
        vctx=$(awk '/^voluntary_ctxt/ {s=s $1"="$2" "} END {print s}' /proc/$pid/status 2>/dev/null)
        fds=$(ls /proc/$pid/fd 2>/dev/null | wc -l)
        echo "NAC_FULLOS_APP_WATCH t=${elapsed}s pid=$pid state=$state utime=$utime stime=$stime threads=$threads wchan=$wchan fds=$fds $vctx"
        [ "$state" = "Z" ] && break
    fi
    sleep "$interval"
    elapsed=$((elapsed + interval))
done
echo "NAC_FULLOS_APP_WATCH_END"
exit 0
