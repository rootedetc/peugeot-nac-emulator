#!/bin/sh
# service-hooks.sh - source the optional guest service hooks with a vehicle gate.
#
# rt-start.sh calls start_service_hooks(). A hook is a self-contained .sh in
# $NAC_RT_SERVICES_D (default /tmp/nac/services.d) that returns promptly and
# starts long-lived helpers in the background.
#
# Vehicle scope: a hook may declare, in its first 50 lines,
#     # NAC_RT_HOOK_VEHICLE=ev    only for EV/BEV/PHEV/HEV profiles
#     # NAC_RT_HOOK_VEHICLE=ice   only for an ICE profile
#     # NAC_RT_HOOK_VEHICLE=any   default
# rt-start.sh exports NAC_RT_EV_ENABLED (1 unless the resolved profile is ice,
# see tools/vehicle_profile.py). An EV hook is skipped when it is 0 and an ICE
# hook is skipped when it is 1, with a marker for the console log. No shipped
# QML or binary is involved; the hook simply never runs.
#
# This file also runs standalone for the offline test:
#     NAC_RT_SERVICES_D=/tmp/hooks NAC_RT_EV_ENABLED=0 sh service-hooks.sh
# It prints the same NAC_RT_SERVICE_HOOK* markers the guest does.

nac_hook_scope() {
    # First NAC_RT_HOOK_VEHICLE=<scope> in the header, validated to ev|ice|any.
    sed -n '1,50p' "$1" 2>/dev/null \
        | sed -n 's/.*NAC_RT_HOOK_VEHICLE=\([A-Za-z]*\).*/\1/p' \
        | head -n 1
}

nac_start_service_hooks() {
    d=${1:-${NAC_RT_SERVICES_D:-/tmp/nac/services.d}}
    ev_enabled=${NAC_RT_EV_ENABLED:-1}
    [ -d "$d" ] || { echo "NAC_RT_SERVICE_HOOKS_ABSENT dir=$d"; return 0; }
    # $2 = the only hooks to run (rt-start passes "17" when the PCL fixture must
    # be seeded BEFORE the master: a client resolves its RCT at pclInitLibrary
    # time, and the settings profile names are read by the app itself, so the
    # rows have to exist before any app starts). Empty = every hook.
    only=${2:-}
    for f in "$d"/*.sh; do
        [ -f "$f" ] || continue
        if [ -n "$only" ]; then
            case "${f##*/}" in
                "$only"-*) ;;
                *) continue ;;
            esac
        fi
        scope=$(nac_hook_scope "$f")
        case "$scope" in
            ev|ice|any) ;;
            *) scope=any ;;
        esac
        if { [ "$scope" = ev ] && [ "$ev_enabled" != 1 ]; } || \
           { [ "$scope" = ice ] && [ "$ev_enabled" = 1 ]; }; then
            echo "NAC_RT_SERVICE_HOOK_SKIPPED_VEHICLE hook=${f##*/} scope=$scope ev_enabled=$ev_enabled"
            continue
        fi
        echo "NAC_RT_SERVICE_HOOK ${f##*/}"
        . "$f"
    done
}

start_service_hooks() {
    nac_start_service_hooks "${NAC_RT_SERVICES_D:-/tmp/nac/services.d}"
}

if [ "${0##*/}" = "service-hooks.sh" ]; then
    start_service_hooks
fi
