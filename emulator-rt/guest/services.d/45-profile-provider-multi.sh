#!/bin/sh
# 45-profile-provider-multi.sh - opt-in multi-client ProfileManagement stand-in
# (B8 root cause, notes/re/b8-master-stall-2026-12-07.md §4).
#
# Why: the master's [0xf5] input is notifyClient(QString clientId, int seat,
# int user, int op) from com.ovip.afw.ProfileManagement.  The shipped single-
# client stub (libNacProfileMock.so) keeps one client id and one notify
# counter, so any other process that registers first/last steals or consumes
# the master's notify - the shape of the ~half-rate org.ovip.uifwk stall.
# This hook starts the multi-client stand-in instead, which notifies EVERY
# registered client with that client's OWN id (what the real
# CProfileManagerWrapper does).
#
# WHERE IT RUNS: hmi-start.sh:start_profile_mock() sources this file at the
# existing pre-master profile boundary - the same place the single-client stub
# starts - so the name is owned BEFORE UIFwkMasterProcess decides its
# [0xf5]&&[0xf6] gate.  Starting it from the post-master service-hook pass was
# too late by construction (the master had already been started/retried).
# rt-start.sh sources the hook directory again later; the pid guard below makes
# the second pass a no-op.
#
# HOW IT RUNS: libNacProfileProviderMulti.so is constructor-only - a shared
# object has no program entry of its own, so `exec "$so"` never runs the
# constructor.  It is started through the established LD_PRELOAD hold pattern
# (the same one start_profile_mock uses for the single-client stub): preload it
# into a sacrificial `busybox sleep`, whose process the constructor then owns
# and loops in.  Nothing is patched and no shipped byte is touched.
#
# Default OFF.  When ON it runs INSTEAD of the single-client stub, because two
# owners of the same bus name is exactly the ambiguity this experiment is
# meant to remove.  Every line the stand-in prints says `standin=1`: it is a
# labelled stand-in, not the real AFW.
#
# Env knobs (all optional):
#   NAC_RT_PROFILE_PROVIDER_MULTI=1        enable (off by default)
#   NAC_RT_PROFILE_MULTI_SO=<path>         provider .so (default: packed path)
#   NAC_RT_PROFILE_MULTI_OP1_MS=<ms>       op=1 delay per client (default 1500)
#   NAC_RT_PROFILE_MULTI_OP2_MS=<ms>       op=2 delay per client (default 6000)
#   NAC_RT_PROFILE_MULTI_USER=<n>          user id in notifyClient  (default 1)
#   NAC_RT_PROFILE_MULTI_WAIT=<s>          readiness wait (default 10)
#
# Markers: NAC_RT_PROFILE_PROVIDER_MULTI_<OFF|MISSING|ALREADY|SKIPPED|ON|PID|
# FALLBACK|NAME_OWNED|FAIL> here, plus the helper's own NAC_PROFILE_MULTI_*
# lines in /tmp/nac-profile-multi.log.
[ "${NAC_RT_PROFILE_PROVIDER_MULTI:-0}" = "1" ] || {
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_OFF"
    return 0
}

if [ -n "${NAC_RT_PROFILE_MULTI_SO:-}" ]; then
    so=$NAC_RT_PROFILE_MULTI_SO
else
    so=/tmp/nac/libNacProfileProviderMulti.so
    [ -e "$so" ] || so=/tmp/nac/services.d/libNacProfileProviderMulti.so
fi
if [ ! -e "$so" ]; then
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_MISSING path=$so"
    return 0
fi

pidfile=/tmp/nac-profile-multi.pid
log=/tmp/nac-profile-multi.log

# Already started at the pre-master boundary (this hook is sourced again by
# rt-start.sh's post-master service-hook pass): nothing to do.
if [ -f "$pidfile" ] &&
   kill -0 "$(cat "$pidfile" 2>/dev/null)" 2>/dev/null; then
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_ALREADY pid=$(cat "$pidfile")"
    return 0
fi

# The single-client stub owns the name only if it is already running.  In the
# intended order this hook runs first; if it is sourced later (post-master
# pass), do not race the stub - say so and stand down.
if [ -f /tmp/nac-profile-mock.pid ] &&
   kill -0 "$(cat /tmp/nac-profile-mock.pid 2>/dev/null)" 2>/dev/null; then
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_SKIPPED reason=single_client_stub_running"
    return 0
fi

echo "NAC_RT_PROFILE_PROVIDER_MULTI_ON so=$so"
# Direct assignment before the command (no subshell), so $! IS the hold
# process and a later `kill "$hold_pid"` stops exactly the process that
# preloaded the .so - same pattern as start_profile_mock's stub launch.
NAC_PROFILE_MULTI_USER="${NAC_RT_PROFILE_MULTI_USER:-1}" \
NAC_PROFILE_MULTI_OP1_MS="${NAC_RT_PROFILE_MULTI_OP1_MS:-1500}" \
NAC_PROFILE_MULTI_OP2_MS="${NAC_RT_PROFILE_MULTI_OP2_MS:-6000}" \
LD_PRELOAD="$so" /bin/busybox sleep 86400 >"$log" 2>&1 &
hold_pid=$!
echo "$hold_pid" >"$pidfile"
echo "NAC_RT_PROFILE_PROVIDER_MULTI_PID pid=$hold_pid"

# Confirm off the critical path (the hook must return promptly).  The .so has
# owned the name only when its constructor printed NAME_OWNED; NAME_BUSY /
# NO_BUS mean the stand-in is not serving, so its hold process is stopped
# instead of lingering for a day owning nothing.
(
    n=0
    limit=${NAC_RT_PROFILE_MULTI_WAIT:-10}
    while [ "$n" -lt "$limit" ]; do
        grep -q 'NAC_PROFILE_MULTI_' "$log" 2>/dev/null && break
        n=$((n + 1)); sleep 1
    done
    if grep -q 'NAC_PROFILE_MULTI_NAME_OWNED' "$log" 2>/dev/null; then
        echo "NAC_RT_PROFILE_PROVIDER_MULTI_NAME_OWNED=1 wait=${n}s"
    else
        reason=no_marker
        grep -q 'NAC_PROFILE_MULTI_NAME_BUSY' "$log" 2>/dev/null && reason=name_busy
        grep -q 'NAC_PROFILE_MULTI_NO_BUS' "$log" 2>/dev/null && reason=no_bus
        echo "NAC_RT_PROFILE_PROVIDER_MULTI_FAIL reason=$reason wait=${n}s"
        kill "$hold_pid" 2>/dev/null
        [ "$(cat "$pidfile" 2>/dev/null)" = "$hold_pid" ] && rm -f "$pidfile"
    fi
) &
return 0
