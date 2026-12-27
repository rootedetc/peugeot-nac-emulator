#!/bin/sh
# Return success only when this SensorFramework process has a SensorDataTx
# thread. A D-Bus name alone does not establish that it can transmit.
# Usage: sensordatatx-ready.sh PID [PROC_ROOT]
set -u
pid=${1:-}
proc_root=${2:-/proc}
case "$pid" in ''|*[!0-9]*) exit 2 ;; esac
for comm in "$proc_root/$pid"/task/*/comm; do
    [ -r "$comm" ] || continue
    IFS= read -r name < "$comm" || continue
    [ "$name" = SensorDataTx ] && exit 0
done
exit 1
