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
#
# HOW IT RUNS: libNacProfileProviderMulti.so is constructor-only - a shared
# object has no program entry of its own, so `exec "$so"` never runs the
# constructor.  It is started through the established LD_PRELOAD hold pattern
# (the same one start_profile_mock uses for the single-client stub): preload it
# into a sacrificial `busybox sleep`, whose process the constructor then owns
# and loops in.  Nothing is patched and no shipped byte is touched.
#
# READINESS: the hook waits synchronously (bounded, opt-in treatment only) for
# the provider's own NAC_PROFILE_MULTI_NAME_OWNED line.  nac_profile_provider_
# multi.c writes that line only after dbus_bus_request_name() returned
# PRIMARY_OWNER, and NAME_BUSY / NO_BUS are its terminal failure lines - so the
# marker is an exact readiness signal, while "the pid is alive" is not (the
# hold process survives a constructor that owned nothing).  This file returns
# 0 when a stand-in is in place and 1 when the treatment was requested but is
# not serving, so start_profile_mock falls back on readiness, not liveness.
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
#   NAC_RT_PROFILE_MULTI_WAIT=<s>          readiness timeout (default 5)
#   NAC_RT_PROFILE_MULTI_HOLD=<exe>        hold executable (default /bin/busybox)
#   NAC_RT_PROFILE_MULTI_DIR=<dir>         pid/log/failed files (default /tmp)
#
# Markers: NAC_RT_PROFILE_PROVIDER_MULTI_<OFF|MISSING|ALREADY|SKIPPED|ON|PID|
# NAME_OWNED|FAIL|FALLBACK|NO_FALLBACK> here, plus the helper's own
# NAC_PROFILE_MULTI_* lines in /tmp/nac-profile-multi.log.
#
# Every shell variable assigned here is nac_pm_*-prefixed (or an env assignment
# scoped to one command), so sourcing this file cannot clobber generic
# variables of the caller's shell.
[ "${NAC_RT_PROFILE_PROVIDER_MULTI:-0}" = "1" ] || {
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_OFF"
    return 0
}

if [ -n "${NAC_RT_PROFILE_MULTI_SO:-}" ]; then
    nac_pm_so=$NAC_RT_PROFILE_MULTI_SO
else
    nac_pm_so=/tmp/nac/libNacProfileProviderMulti.so
    [ -e "$nac_pm_so" ] || nac_pm_so=/tmp/nac/services.d/libNacProfileProviderMulti.so
fi
if [ ! -e "$nac_pm_so" ]; then
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_MISSING path=$nac_pm_so"
    return 1
fi

nac_pm_dir=${NAC_RT_PROFILE_MULTI_DIR:-/tmp}
nac_pm_pidfile=$nac_pm_dir/nac-profile-multi.pid
nac_pm_log=$nac_pm_dir/nac-profile-multi.log
nac_pm_failed=$nac_pm_dir/nac-profile-multi.failed
nac_pm_hold=${NAC_RT_PROFILE_MULTI_HOLD:-/bin/busybox}

# A failed pre-master attempt is final for this boot: the post-master
# services.d pass (and any later caller) must not retry it after the master
# decision - a late owner cannot re-open the one-shot [0xf5]&&[0xf6] gate.
if [ -f "$nac_pm_failed" ]; then
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_SKIPPED reason=premaster_failed"
    return 1
fi

# Already started at the pre-master boundary (this hook is sourced again by
# rt-start.sh's post-master service-hook pass): nothing to do.
if [ -f "$nac_pm_pidfile" ] &&
   kill -0 "$(cat "$nac_pm_pidfile" 2>/dev/null)" 2>/dev/null; then
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_ALREADY pid=$(cat "$nac_pm_pidfile")"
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

echo "NAC_RT_PROFILE_PROVIDER_MULTI_ON so=$nac_pm_so"
# Direct assignment before the command (no subshell), so $! IS the hold
# process and a later `kill "$nac_pm_hold_pid"` stops exactly the process that
# preloaded the .so - same pattern as start_profile_mock's stub launch.
NAC_PROFILE_MULTI_USER="${NAC_RT_PROFILE_MULTI_USER:-1}" \
NAC_PROFILE_MULTI_OP1_MS="${NAC_RT_PROFILE_MULTI_OP1_MS:-1500}" \
NAC_PROFILE_MULTI_OP2_MS="${NAC_RT_PROFILE_MULTI_OP2_MS:-6000}" \
LD_PRELOAD="$nac_pm_so" "$nac_pm_hold" sleep 86400 >"$nac_pm_log" 2>&1 &
nac_pm_hold_pid=$!
echo "$nac_pm_hold_pid" >"$nac_pm_pidfile"
echo "NAC_RT_PROFILE_PROVIDER_MULTI_PID pid=$nac_pm_hold_pid"

# Bounded synchronous wait for actual ownership.  The loop is deliberately in
# the foreground: callers decide on THIS return status, and a background
# confirmation could only arrive after the master had already been started.
nac_pm_state=none
nac_pm_n=0
nac_pm_limit=${NAC_RT_PROFILE_MULTI_WAIT:-5}
while [ "$nac_pm_n" -lt "$nac_pm_limit" ]; do
    if grep -q 'NAC_PROFILE_MULTI_NAME_OWNED' "$nac_pm_log" 2>/dev/null; then
        nac_pm_state=owned
        break
    fi
    if grep -q 'NAC_PROFILE_MULTI_NAME_BUSY' "$nac_pm_log" 2>/dev/null; then
        nac_pm_state=name_busy
        break
    fi
    if grep -q 'NAC_PROFILE_MULTI_NO_BUS' "$nac_pm_log" 2>/dev/null; then
        nac_pm_state=no_bus
        break
    fi
    nac_pm_n=$((nac_pm_n + 1))
    sleep 1
done
if [ "$nac_pm_state" = owned ]; then
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_NAME_OWNED=1 wait=${nac_pm_n}s"
    return 0
fi
[ "$nac_pm_state" = none ] && nac_pm_state=timeout
echo "NAC_RT_PROFILE_PROVIDER_MULTI_FAIL reason=$nac_pm_state wait=${nac_pm_n}s"
kill "$nac_pm_hold_pid" 2>/dev/null
[ "$(cat "$nac_pm_pidfile" 2>/dev/null)" = "$nac_pm_hold_pid" ] &&
    rm -f "$nac_pm_pidfile"
: >"$nac_pm_failed"
return 1
