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
# Preload hand-off (B17): this script runs under /bin/sh (busybox on the
# guest), which does NOT link libpthread. A preload meant for the app must
# therefore never enter THIS shell's environment: libNacStreamBridge.so starts
# its input thread from its constructor (init_stream_thread -> pthread_create
# when NAC_RT_STREAM is set), and ld.so kills the shell with
#   /bin/sh: symbol lookup error: .../libNacStreamBridge.so: undefined symbol: pthread_create
# before the first line of this script runs - an unset inside the script could
# never help. Callers put such preloads in NAC_FAKE_UNIT_PRELOAD instead;
# nac_exec() re-exports them only on the final exec, together with any
# inherited LD_PRELOAD and the opt-in NAC_MASTER_PRELOAD observers. The app's
# preload chain is then exactly what it would have been, and the wrapper shell
# itself is clean.
#
# usage: nac-fake-unit.sh <unit> <command...>
unit=$1
shift
# Final exec of the real app: hand the preload chain over in one assignment.
nac_exec() {
    pre=${NAC_MASTER_PRELOAD:-}
    [ -n "${NAC_FAKE_UNIT_PRELOAD:-}" ] && pre="${pre:+$pre:}$NAC_FAKE_UNIT_PRELOAD"
    [ -n "${LD_PRELOAD:-}" ] && pre="${pre:+$pre:}$LD_PRELOAD"
    # Internal hand-off only: the app sees the preload, never this variable.
    unset NAC_FAKE_UNIT_PRELOAD
    if [ -n "$pre" ]; then
        LD_PRELOAD=$pre exec "$@"
    fi
    exec "$@"
}
[ -n "$unit" ] || { echo "NAC_FAKE_UNIT fail_no_unit"; nac_exec "$@"; }
echo "NAC_FAKE_UNIT_START unit=$unit pid=$$ t=$(date +%s 2>/dev/null) argv=$*"
if [ -n "${NAC_FAKE_UNIT_PRELOAD:-}" ]; then
    echo "NAC_FAKE_UNIT_PRELOAD handoff=1 exec_only=1 path=$NAC_FAKE_UNIT_PRELOAD"
fi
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
# NAC_MASTER_PRELOAD is set; nothing else changes. nac_exec() keeps the
# historical order (NAC_MASTER_PRELOAD first, then any inherited LD_PRELOAD).
nac_exec "$@"
