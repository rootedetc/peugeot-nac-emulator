#!/bin/sh
# ExecStartPost receives systemd's MAINPID. Bound the gate to avoid a hang.
set -u
pid=${1:-}
case "$pid" in ''|*[!0-9]*|0) exit 1 ;; esac
remaining=60
while [ "$remaining" -gt 0 ]; do
    /bin/sh /run/nac-full/sensordatatx-ready.sh "$pid" && exit 0
    kill -0 "$pid" 2>/dev/null || exit 1
    sleep 1
    remaining=$((remaining - 1))
done
echo 'NAC_SENSORDATATX_READY timeout' >&2
exit 1
