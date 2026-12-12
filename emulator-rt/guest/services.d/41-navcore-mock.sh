#!/bin/sh
# 41-navcore-mock.sh - opt-in data-only provider for org.genivi.navigationcore.*
#                       and com.tomtom.mapupdate.MapUpdate
#
# B3: NavigationApp aborts when org.genivi.navigationcore.MapMatchedPosition is
# not owned.  On the car GenKit owns all six names; in this lane GenKit starts
# but never gets there.  This hook starts the guest-side data-only provider
# (nac_navcore_mock.c) so the shipped client's startup check passes.
#
# Map-update (notes/re/nav-mapstatus-crash-2026-12-12.md): the same provider
# also owns com.tomtom.mapupdate.MapUpdate at /com/tomtom/mapupdate, so the
# shipped QtSF client's IMapUpdateMapUpdate interface loads instead of staying
# null and detonating in requestMapVisibilityStatus (+0xc8).  One env var owns
# everything, which keeps the guest entry line at a single LD_PRELOAD token.
#
# No pixels, no map data, no QML, no shipped-byte edits.  Default off.
#   NAC_RT_NAVCORE_MOCK=1        start the provider
#   NAC_RT_NAVCORE_MOCK_TRACE=1  log every inbound member call
#   NAC_RT_NAVCORE_LAT/LON       GPS fixture doubles (default 47.5126/6.7986)
#   NAC_MAPUPDATE_VISIBLE        RequestMapVisibilityStatus reply (default 1)
#
# Markers: NAC_NAVCORE_NAME_OWNED / NAC_NAVCORE_MOCK_READY (from the helper),
# NAC_MAPUPDATE_NAME_OWNED / NAC_MAPUPDATE_MOCK_READY (from the helper),
# NAC_MOCK_NAVCORE_HOOK (from this file).
[ "${NAC_RT_NAVCORE_MOCK:-0}" = "1" ] || return 0

so=${NAC_RT_NAVCORE_SO:-/tmp/nac/services.d/libNacNavcoreMock.so}
[ -e "$so" ] || so=/tmp/nac/libNacNavcoreMock.so
if [ ! -e "$so" ]; then
    echo "NAC_MOCK_NAVCORE_HOOK missing=$so"
    return 0
fi
(
    tries=0
    while ! dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk \
            2>/dev/null | grep -q 'boolean true'; do
        tries=$((tries + 1))
        [ "$tries" -lt 120 ] || { echo NAC_MOCK_NAVCORE_NO_MASTER; exit 2; }
        sleep 1
    done
    echo "NAC_MOCK_NAVCORE_HOOK start=$so"
    NAC_NAVCORE_MOCK=1 \
    NAC_NAVCORE_TRACE="${NAC_RT_NAVCORE_MOCK_TRACE:-0}" \
    NAC_NAVCORE_LAT="${NAC_RT_NAVCORE_LAT:-47.5126}" \
    NAC_NAVCORE_LON="${NAC_RT_NAVCORE_LON:-6.7986}" \
        LD_PRELOAD="$so" /bin/busybox true
) >/tmp/nac-navcore-mock.log 2>&1 &
return 0
