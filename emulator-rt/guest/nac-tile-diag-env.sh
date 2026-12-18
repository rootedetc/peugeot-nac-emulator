#!/bin/sh
# nac-tile-diag-env.sh — ONE definition of the tile-diagnostics switch file.
#
# Why this file exists: on-demand tile apps are launched by nac-tile-apps.sh
# from the extra.cmd channel, i.e. in a shell that does not inherit
# hmi-start.sh's exports. hmi-start.sh therefore persists the diagnostic
# switches into a RAM file and the launcher loads them back.
#
# The writer and the loader used to repeat the key list by hand. A key added or
# forwarded on only one side was then silently ignored: the host forwarded
# NAC_RT_NAV_OPEN_SPY/NAC_RT_NAV_SPY_REGISTRY and the spy .so was packed, but
# the launcher's copy of the switch list could lose it, so libNacNavOpenSpy.so
# never reached NavKitApp. Both directions now share the list below.
#
# The file is RAM-only (/tmp), written during boot and absent in normal boots.
# Defaults are the launcher's historical ones: tracing off, nav stack wait 20 s,
# nav open spy off, registry snapshot on when the spy is on.
#
# Usage:
#   . /tmp/nac/nac-tile-diag-env.sh
#   nac_tile_diag_write     # hmi-start.sh, boot environment -> file
#   nac_tile_diag_load      # nac-tile-apps.sh, file -> exported launcher env
#
# NAC_TILE_DIAG_ENV overrides the path for the offline tests only; the guest
# default is the real persistence path used by the boot lane and the launcher.

NAC_TILE_DIAG_ENV=${NAC_TILE_DIAG_ENV:-/tmp/nac-tile-diag.env}

nac_tile_diag_write() {
    nac_tdiag_file=${NAC_TILE_DIAG_ENV:-/tmp/nac-tile-diag.env}
    nac_tdiag_tmp=${nac_tdiag_file}.tmp.$$
    if {
        printf 'NAC_TILE_DBUS_TRACE=%s\n' "${NAC_RT_DBUS_TRACE:-0}"
        printf 'NAC_TILE_QML_TRACE=%s\n' "${NAC_RT_APP_QML_TRACE:-0}"
        printf 'NAC_TILE_QT_DEBUG=%s\n' "${NAC_RT_APP_QT_DEBUG:-0}"
        printf 'NAC_RT_FAKE_UNITS=%s\n' "${NAC_RT_FAKE_UNITS:-0}"
        printf 'NAC_RT_STAT_SPY=%s\n' "${NAC_RT_STAT_SPY:-0}"
        printf 'NAC_RT_STAT_SPY_ALL=%s\n' "${NAC_RT_STAT_SPY_ALL:-0}"
        printf 'NAC_RT_NAV_WAIT_SECS=%s\n' "${NAC_RT_NAV_WAIT_SECS:-20}"
        printf 'NAC_RT_NAV_STACK_ALL=%s\n' "${NAC_RT_NAV_STACK_ALL:-0}"
        printf 'NAC_RT_DRIVE_OBC=%s\n' "${NAC_RT_DRIVE_OBC:-0}"
        printf 'NAC_RT_EV_ENABLED=%s\n' "${NAC_RT_EV_ENABLED:-1}"
        printf 'NAC_RT_VEHICLE_KIND=%s\n' "${NAC_RT_VEHICLE_KIND:-auto}"
        printf 'NAC_RT_NAV_OPEN_SPY=%s\n' "${NAC_RT_NAV_OPEN_SPY:-0}"
        printf 'NAC_RT_NAV_SPY_REGISTRY=%s\n' "${NAC_RT_NAV_SPY_REGISTRY:-1}"
        printf 'NAC_RT_NAV_HOLDER_BIND=%s\n' "${NAC_RT_NAV_HOLDER_BIND:-0}"
        printf 'NAC_RT_NAV_HOLDER_TRACE=%s\n' "${NAC_RT_NAV_HOLDER_TRACE:-0}"
        # nav run5 (notes/re/nav-prebus-death-2026-12-07.md §7): the hang
        # watchdog period in ms (0 = off) and the stock NAVKIT_REFLECTION_PORT
        # suffix form.  Both are diagnostics; both default to the run4 values.
        printf 'NAC_RT_NAV_HOLDER_WD=%s\n' "${NAC_RT_NAV_HOLDER_WD:-0}"
        printf 'NAC_RT_NAV_REFLECTION_SUFFIX=%s\n' \
            "${NAC_RT_NAV_REFLECTION_SUFFIX:-0}"
        # nav run3: name NavKitApp's crash PC.  Read by start_nav_stack (the
        # app is launched there, not by start_one), which adds libNacCrash.so
        # first in NavKitApp's LD_PRELOAD.
        printf 'NAC_RT_CRASH_PRELOAD=%s\n' "${NAC_RT_CRASH_PRELOAD:-0}"
        printf 'NAC_TILE_CLIMATE_PORT=%s\n' "${NAC_TILE_CLIMATE_PORT:-5562}"
        printf 'NAC_TILE_MMS_MODE=%s\n' "${NAC_TILE_MMS_MODE:-off}"
        printf 'NAC_TILE_PHONE_MODE=%s\n' "${NAC_TILE_PHONE_MODE:-off}"
        printf 'NAC_TILE_PHONE_KEY_PROBE=%s\n' "${NAC_TILE_PHONE_KEY_PROBE:-0}"
        printf 'NAC_TILE_PHONE_KEYS=%s\n' "${NAC_TILE_PHONE_KEYS:-}"
        printf 'NAC_PHONE_MOCK_DEVICE_CONNECTION=%s\n' \
            "${NAC_PHONE_MOCK_DEVICE_CONNECTION:-2}"
        printf 'NAC_PHONE_MOCK_TYPE_SWEEP=%s\n' "${NAC_PHONE_MOCK_TYPE_SWEEP:-}"
        # Values start_phone_provider passes to the stand-in besides the sweep
        # knobs. Written here too so the launcher's own children see the run's
        # fixture text; qemu_rt3 forwards the same names verbatim.
        printf 'NAC_PHONE_MOCK_ACTIVATION=%s\n' "${NAC_PHONE_MOCK_ACTIVATION:-}"
        printf 'NAC_PHONE_MOCK_PHONES=%s\n' "${NAC_PHONE_MOCK_PHONES:-}"
        printf 'NAC_TILE_PHONE_STACK=%s\n' "${NAC_TILE_PHONE_STACK:-1}"
        printf 'NAC_TILE_PHONE_READY_SECS=%s\n' "${NAC_TILE_PHONE_READY_SECS:-20}"
        # Wave 12 Settings lane: the bridge's opt-in hit-probe switch must
        # reach the on-demand tile apps too. SettingsApp is launched from the
        # extra.cmd shell, which does not inherit the boot environment; this
        # persisted copy is the only path that carries the knob there.
        printf 'NAC_RT_SETTINGS_TOUR=%s\n' "${NAC_RT_SETTINGS_TOUR:-0}"
        printf 'NAC_RT_HIT_PROBE=%s\n' "${NAC_RT_HIT_PROBE:-0}"
        # Wave 3F media lane (2026-12-18): the bridge's opt-in stock
        # focus/activate channel for MediaApp. Same trap as the settings knobs
        # above: without this persisted copy the launcher reads the knob as
        # unset and passes 0 to the app (run A measured exactly that: raw-mouse
        # NAC_RT_INJECT lines, no NAC_MEDIA_ACTIVATE).
        printf 'NAC_RT_MEDIA_TOUR=%s\n' "${NAC_RT_MEDIA_TOUR:-0}"
    } >"$nac_tdiag_tmp" 2>/dev/null; then
        mv "$nac_tdiag_tmp" "$nac_tdiag_file" 2>/dev/null && return 0
    fi
    rm -f "$nac_tdiag_tmp" 2>/dev/null
    return 1
}

nac_tile_diag_load() {
    nac_tdiag_file=${NAC_TILE_DIAG_ENV:-/tmp/nac-tile-diag.env}
    [ -f "$nac_tdiag_file" ] || return 1
    . "$nac_tdiag_file"
    # The launcher's children (nav stack, fake-unit wrapper, provider mocks)
    # are separate processes and only see exported variables.
    export NAC_TILE_DBUS_TRACE NAC_TILE_QML_TRACE NAC_TILE_QT_DEBUG
    export NAC_RT_FAKE_UNITS NAC_RT_STAT_SPY NAC_RT_STAT_SPY_ALL
    export NAC_RT_NAV_WAIT_SECS NAC_RT_NAV_STACK_ALL NAC_RT_EV_ENABLED
    export NAC_RT_DRIVE_OBC NAC_RT_VEHICLE_KIND NAC_RT_NAV_OPEN_SPY NAC_RT_NAV_SPY_REGISTRY
    export NAC_RT_NAV_HOLDER_BIND NAC_RT_NAV_HOLDER_TRACE NAC_RT_CRASH_PRELOAD
    export NAC_RT_NAV_HOLDER_WD NAC_RT_NAV_REFLECTION_SUFFIX
    export NAC_TILE_CLIMATE_PORT NAC_TILE_MMS_MODE NAC_TILE_PORT_BASE
    # Phone lane (D6): the launcher's provider/sweep knobs.  Only the switch
    # names are persisted here; every NAC_PHONE_MOCK_* fixture value is also in
    # qemu_rt3's verbatim forward list, so both paths carry them.
    export NAC_TILE_PHONE_MODE NAC_TILE_PHONE_KEY_PROBE NAC_TILE_PHONE_KEYS
    export NAC_PHONE_MOCK_DEVICE_CONNECTION NAC_PHONE_MOCK_TYPE_SWEEP
    export NAC_PHONE_MOCK_ACTIVATION NAC_PHONE_MOCK_PHONES
    export NAC_TILE_PHONE_STACK NAC_TILE_PHONE_READY_SECS
    # Wave 12 Settings lane: exported so the tile-app children (the bridge
    # preload inside SettingsApp) can read the opt-in.
    export NAC_RT_HIT_PROBE NAC_RT_SETTINGS_TOUR
    # Wave 3F media lane: same export for the MediaApp bridge channel.
    export NAC_RT_MEDIA_TOUR
    return 0
}
