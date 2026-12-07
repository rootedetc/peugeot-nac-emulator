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
# Default OFF.  When ON it runs INSTEAD of the single-client stub, because two
# owners of the same bus name is exactly the ambiguity this experiment is
# meant to remove.  Every line the stand-in prints says `standin=1`: it is a
# labelled stand-in, not the real AFW.
#
# Env knobs (all optional):
#   NAC_RT_PROFILE_PROVIDER_MULTI=1        enable (off by default)
#   NAC_RT_PROFILE_MULTI_OP1_MS=<ms>       op=1 delay per client (default 1500)
#   NAC_RT_PROFILE_MULTI_OP2_MS=<ms>       op=2 delay per client (default 6000)
#   NAC_RT_PROFILE_MULTI_USER=<n>          user id in notifyClient  (default 1)
#
# Markers: NAC_RT_PROFILE_PROVIDER_MULTI_<ON|OFF|MISSING> here, plus the
# helper's own NAC_PROFILE_MULTI_* lines in /tmp/nac-profile-multi.log.
[ "${NAC_RT_PROFILE_PROVIDER_MULTI:-0}" = "1" ] || {
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_OFF"
    return 0
}

so=/tmp/nac/libNacProfileProviderMulti.so
[ -e "$so" ] || so=/tmp/nac/services.d/libNacProfileProviderMulti.so
if [ ! -e "$so" ]; then
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_MISSING path=$so"
    return 0
fi

# Refuse to double-own: the single-client stub (if already started) keeps its
# name and this hook stands down with a marker instead of racing it.
if [ -f /tmp/nac-profile-mock.pid ] &&
   kill -0 "$(cat /tmp/nac-profile-mock.pid 2>/dev/null)" 2>/dev/null; then
    echo "NAC_RT_PROFILE_PROVIDER_MULTI_SKIPPED reason=single_client_stub_running"
    return 0
fi

echo "NAC_RT_PROFILE_PROVIDER_MULTI_ON so=$so"
(
    NAC_PROFILE_MULTI_USER="${NAC_RT_PROFILE_MULTI_USER:-1}" \
    NAC_PROFILE_MULTI_OP1_MS="${NAC_RT_PROFILE_MULTI_OP1_MS:-1500}" \
    NAC_PROFILE_MULTI_OP2_MS="${NAC_RT_PROFILE_MULTI_OP2_MS:-6000}" \
        exec "$so"
) >/tmp/nac-profile-multi.log 2>&1 &
echo $! >/tmp/nac-profile-multi.pid
echo "NAC_RT_PROFILE_PROVIDER_MULTI_PID pid=$!"
return 0
