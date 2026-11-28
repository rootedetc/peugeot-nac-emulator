#!/bin/sh
# verbose-log-mirror.sh - opt-in tagged mirror of the guest logs to the serial
# console, used by tools/log_window.py (run-real.sh --logs sets
# NAC_RT_VERBOSE=1, which is the only way this starts).
#
# Why: /tmp/nac-combined-hmi.log, /tmp/nac-tile-apps/*.log and
# /tmp/nac-dbus-watch.log live inside the guest; the host only sees the serial
# console (run_dir/console.log) and the extra.cmd command channel. This script
# streams those files to the console with a stable tag per source so the host
# window can demultiplex them into tabs without reading guest files or polling
# extra.cmd (which would compete with the tile router).
#
# Default lane is untouched: NAC_RT_VERBOSE is 0/unset and this exits before
# touching any log. Verbose mode increases UART traffic, so run-real.sh also
# turns on the DLT / HMI_TAIL / DBUS_TRACE sources for the same run; see
# notes/UX-LOGS-VEHICLE-2026-11-28.md.
#
# Tags: [[HMI]] [[MASTER]] [[AFW]] [[DLT]] [[DBUS]] [[TILES]] [[TILE:<name>]]
# No content is generated; every line is a line a shipped process wrote.

[ "${NAC_RT_VERBOSE:-0}" = "1" ] || { echo "NAC_RT_LOG_MIRROR_SKIPPED"; exit 0; }

work=/tmp/nac-log-mirror
mkdir -p "$work" 2>/dev/null || { echo "NAC_RT_LOG_MIRROR_FAILED reason=tmp"; exit 0; }
seen="$work/seen"
: > "$seen" 2>/dev/null || { echo "NAC_RT_LOG_MIRROR_FAILED reason=seen"; exit 0; }

start_tail() {  # tag file
    [ -f "$2" ] || return 0
    key=$(printf '%s|%s' "$1" "$2" | /bin/busybox tr '/ .' '___')
    /bin/busybox grep -qxF "$key" "$seen" 2>/dev/null && return 0
    printf '%s\n' "$key" >>"$seen" 2>/dev/null
    # One tail per source; awk prefixes every line and flushes it immediately
    # (busybox 1.21 awk implements fflush(); if a build drops it, lines arrive
    # in buffered batches instead, never lost).
    ( /bin/busybox tail -n +1 -f "$2" 2>/dev/null \
        | /bin/busybox awk -v tag="$1" '{ print tag " " $0; fflush() }' ) &
}

echo "NAC_RT_LOG_MIRROR_STARTED pid=$$ tags=HMI,MASTER,AFW,DLT,DBUS,TILES,TILE"

while :; do
    start_tail '[[HMI]]'    /tmp/nac-combined-hmi.log
    start_tail '[[MASTER]]' /tmp/nac-hmi-master.log
    start_tail '[[AFW]]'    /tmp/nac-hmi-framework.log
    start_tail '[[DLT]]'    /tmp/nac-dlt-receive.log
    start_tail '[[DBUS]]'   /tmp/nac-dbus-watch.log
    start_tail '[[TILES]]'  /tmp/nac-tile-apps.log
    for f in /tmp/nac-tile-apps/*.log; do
        [ -f "$f" ] || continue
        start_tail "[[TILE:${f##*/}]]" "$f"
    done
    sleep 2
done
