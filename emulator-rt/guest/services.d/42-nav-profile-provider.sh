#!/bin/sh
# 42-nav-profile-provider.sh - opt-in provider for the nav engine's
# ActiveUserProfileManager dependency (T-NAV-4).
#
# Why: NavigationApp resolves INavKit/UserProfile/IActiveUserProfileManager and
# its shipped stub, unable to reach a provider, answers addObserver() by
# throwing std::__throw_bad_function_call (_ZNK10QIODevice4readEv).  The engine
# has no exception tables, so "terminate called after throwing ..." follows and
# the process dies (rc=134, or rc=139 on the same site).  See
# emulator-rt/guest-src/nac_profile_provider.h for the evidence trail.
#
# This hook starts a data-only provider on the reflection socket so the
# observable changes from a crash to the engine's own NDS diagnostics.  It
# draws nothing and touches no shipped byte.  Default OFF.
#
# Env knobs:
#   NAC_RT_PROFILE_PROVIDER=1         start the provider (off by default)
#   NAC_RT_PROFILE_PROVIDER_TRACE=1   log every request/reply
#   NAC_RT_PROFILE_PROVIDER_SOCK      endpoint (default: header value)
#   NAC_RT_PROFILE_PROVIDER_WAIT=N    seconds to wait for the master (default 30)
#
# Markers: NAC_MOCK_PROFILE_PROVIDER_HOOK (this file) plus the helper's own
# NAC_PROFILE_PROVIDER_READY / _REQUEST / _REPLY lines in
# /tmp/nac-profile-provider.log.  Nothing here fabricates a reply: every line
# in the log is written by the process that actually serves the socket.
[ "${NAC_RT_PROFILE_PROVIDER:-0}" = "1" ] || return 0

so=${NAC_RT_PROFILE_PROVIDER_SO:-/tmp/nac/services.d/libNacProfileProvider.so}
[ -e "$so" ] || so=/tmp/nac/libNacProfileProvider.so
if [ ! -e "$so" ]; then
    echo "NAC_MOCK_PROFILE_PROVIDER_HOOK missing=$so" >/dev/null
    return 0
fi

sock=${NAC_RT_PROFILE_PROVIDER_SOCK:-/run/navkit/activeuserprofilemanager}
# The nav engine's reflection endpoint, not the HMI master's: wait for the
# navkit stack's socket directory to exist (NavKitApp/GenKit create it). The
# master is only a loose bound so a boot without nav does not hang this hook.
(
    tries=0
    limit=${NAC_RT_PROFILE_PROVIDER_WAIT:-30}
    while [ ! -d "$(dirname "$sock")" ]; do
        tries=$((tries + 1))
        [ "$tries" -lt "$limit" ] || break
        sleep 1
    done
    echo "NAC_MOCK_PROFILE_PROVIDER_HOOK start=$so sock=$sock"
    NAC_PROFILE_PROVIDER_SOCK="$sock" \
    NAC_PROFILE_PROVIDER_TRACE="${NAC_RT_PROFILE_PROVIDER_TRACE:-0}" \
        exec "$so"
) >/tmp/nac-profile-provider.log 2>&1 &
return 0
