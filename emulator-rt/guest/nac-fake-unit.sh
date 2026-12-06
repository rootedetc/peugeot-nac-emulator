#!/bin/sh
# nac-fake-unit.sh - opt-in (NAC_RT_FAKE_UNITS=1) wrapper that puts the process
# it will exec into a fake systemd "name=systemd" cgroup hierarchy.
#
# Why: libsystemd-login's sd_pid_get_unit() (imported by NodeStateManager and
# the persistence client) reads /proc/<pid>/cgroup, looks for the
# "name=systemd" hierarchy and requires a path of the form
# /system/<unit>.service. The real systemd creates that; this diagnostic lane
# has no systemd, so the persistence client (PCL) fails to initialise and NSM
# cannot read ApplicationMode / the master cannot read the Last User Context.
# Mounting a named cgroup v1 hierarchy and joining a /system/<unit> group is the
# minimal faithful stand-in for what systemd provides (no fake replies, no
# patched libraries; the process really is in that cgroup).
#
# usage: nac-fake-unit.sh <unit> <command...>
unit=$1
shift
[ -n "$unit" ] || { echo "NAC_FAKE_UNIT fail_no_unit"; exec "$@"; }
echo "NAC_FAKE_UNIT_START unit=$unit pid=$$ t=$(date +%s 2>/dev/null) argv=$*"
if [ "${NAC_RT_FAKE_UNITS:-0}" = "1" ]; then
    hier=/tmp/nac-systemd-cgroup
    mkdir -p "$hier" 2>/dev/null
    if ! grep -q "$hier cgroup" /proc/mounts 2>/dev/null; then
        mount -t cgroup -o none,name=systemd systemd "$hier" 2>/dev/null
    fi
    if mkdir -p "$hier/system/$unit" 2>/dev/null; then
        if echo $$ > "$hier/system/$unit/cgroup.procs" 2>/dev/null; then
            echo "NAC_FAKE_UNIT ok unit=$unit pid=$$ path=/system/$unit"
        else
            echo "NAC_FAKE_UNIT fail_cgroup_procs unit=$unit"
        fi
    else
        echo "NAC_FAKE_UNIT fail_mkdir unit=$unit (cgroup mount unavailable)"
    fi
fi
# Opt-in root-cause observer (tools/master_stall_probe.py): the probe hands the
# master's own observers here so they survive this wrapper's exec. Off unless
# NAC_MASTER_PRELOAD is set; nothing else changes.
if [ -n "${NAC_MASTER_PRELOAD:-}" ]; then
    LD_PRELOAD="${NAC_MASTER_PRELOAD}${LD_PRELOAD:+:$LD_PRELOAD}" exec "$@"
fi
# Tile-app preload (stream bridge etc.). The wrapper itself runs with an empty
# LD_PRELOAD: busybox does not link libpthread, so a bridge that needs
# pthread_create would abort in the loader before the app is exec'd. The
# launcher passes the chain here and it is applied only to the final exec.
if [ -n "${NAC_FAKE_UNIT_APP_PRELOAD:-}" ]; then
    LD_PRELOAD="${NAC_FAKE_UNIT_APP_PRELOAD}${LD_PRELOAD:+:$LD_PRELOAD}" exec "$@"
fi
exec "$@"
