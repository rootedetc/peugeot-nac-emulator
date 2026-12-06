#!/bin/sh
# nac-home-bar.sh — guest side of the host physical quick-button bar.
#
# The host window (tools/home_bar.py) writes ONE line into the run's console
# mailbox (<run-dir>/extra.cmd) per button press. That line runs this script
# inside the guest and then echoes an ack:
#
#   sh /tmp/nac/nac-home-bar.sh tile media 2>&1 | tee -a ... &
#   echo NAC_HOME_BAR_ACK seq=<n> token=<t> button=MEDIA
#
# This script only starts/drives SHIPPED binaries and prints NAC_HOME_BAR_*
# markers. It never draws a frame, never patches QML and never fakes a screen.
#
# Usage:
#   nac-home-bar.sh tile <media|nav|settings|phone|apps|drive>
#   nac-home-bar.sh home             stock HOME input command (0x20)
#   nac-home-bar.sh climate          real ClimateApplication show path
#   nac-home-bar.sh climate-status   probe only (read-only)
#
# Buttons and their real stock path:
#   HOME          the stock input command: ClientBroker sltForceInputNotification
#                 (HMIInternalApplication, 32=0x20) -> HMIMaster ->
#                 CommandManager -> CCarouselHandler requestShow(HMI_2115).
#                 Implemented by /tmp/nac/nac-home-cmd.sh; the sidebar has no
#                 HOME control on this firmware.
#   AC            com.ovip.hmi.ClimateService /OClimateHMIService
#                 com.ovip.hmi.ClimateHMIService.sltShowClimateScreen(int32:0)
#                 in the shipped ClimateApplication. The owned bus name is
#                 com.ovip.hmi.ClimateService; ClimateHMIService is the
#                 interface/activation alias (notes/re/climate-service-
#                 ownership-2026-12-06.md).
#   NAV..APPS     /tmp/nac/nac-tile-apps.sh start <tile> (the existing real
#                 launcher + domain/LUC show path used by the carousel clicks);
#                 NAC_HOME_BAR_TILE_APPS overrides the path for host-side tests.
#
# AC status today: no lane starts ClimateApplication, so nobody owns
# com.ovip.hmi.ClimateService. The button therefore reports
# NAC_HOME_BAR_AC_UNAVAILABLE instead of showing anything. As soon as the name
# is owned (data/services lane starts the app) the SAME button drives the real
# show call with no code change. NAC_HOME_BAR_AC_LAUNCH=1 additionally starts
# the shipped binary for investigation; it has no viewer stream in this lane,
# so that is reported as launch-only, never as a visible climate screen.

NAC_BUS=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}
DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-$NAC_BUS}
DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-$NAC_BUS}
export DBUS_SYSTEM_BUS_ADDRESS DBUS_SESSION_BUS_ADDRESS

TILE_APPS=${NAC_HOME_BAR_TILE_APPS:-/tmp/nac/nac-tile-apps.sh}
HOME_CMD=${NAC_HOME_BAR_HOME_CMD:-/tmp/nac/nac-home-cmd.sh}
CLIMATE_BUS=com.ovip.hmi.ClimateService
CLIMATE_PATH=/OClimateHMIService
CLIMATE_IFACE=com.ovip.hmi.ClimateHMIService
CLIMATE_METHOD=sltShowClimateScreen
CLIMATE_BIN=/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication
AC_WAIT=${NAC_HOME_BAR_AC_WAIT:-60}

owned() {   # bus -> 0 when the name currently has an owner
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null \
        | grep -q 'boolean true'
}

tile() {   # tile
    t=$1
    case "$t" in
        media|nav|settings|phone|apps|drive) ;;
        *) echo "NAC_HOME_BAR_TILE_UNKNOWN tile=$t"; return 2 ;;
    esac
    if [ ! -x "$TILE_APPS" ] && [ ! -f "$TILE_APPS" ]; then
        echo "NAC_HOME_BAR_TILE_UNAVAILABLE tile=$t reason=no_launcher path=$TILE_APPS"
        return 1
    fi
    echo "NAC_HOME_BAR_TILE tile=$t launcher=$TILE_APPS"
    exec /bin/sh "$TILE_APPS" start "$t"
}

home_command() {
    if [ -f "$HOME_CMD" ]; then
        echo "NAC_HOME_BAR_HOME exec=$HOME_CMD"
        /bin/sh "$HOME_CMD"
        return $?
    fi
    echo "NAC_HOME_BAR_HOME_MISSING path=$HOME_CMD"
    return 1
}

climate_show() {
    echo "NAC_HOME_BAR_AC_SHOW_BEGIN bus=$CLIMATE_BUS path=$CLIMATE_PATH" \
         "method=$CLIMATE_METHOD purpose=0"
    dbus-send --system --print-reply --reply-timeout=5000 \
        --dest="$CLIMATE_BUS" "$CLIMATE_PATH" \
        "${CLIMATE_IFACE}.${CLIMATE_METHOD}" int32:0 2>&1 \
        | while IFS= read -r line; do echo "NAC_HOME_BAR_AC_REPLY $line"; done
    echo "NAC_HOME_BAR_AC_SHOW_END"
}

climate_launch() {
    [ -x "$CLIMATE_BIN" ] || {
        echo "NAC_HOME_BAR_AC_LAUNCH_SKIPPED reason=no_binary path=$CLIMATE_BIN"
        return 1
    }
    echo "NAC_HOME_BAR_AC_LAUNCH binary=$CLIMATE_BIN stream=none"
    (
        cd "${CLIMATE_BIN%/*}" 2>/dev/null || cd /
        /bin/busybox env -i \
            PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp XDG_CACHE_HOME=/tmp/nac-qtcache/apps/climate \
            QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1:/usr/lib/qt5/qml \
            QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework \
            QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic \
            DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" DBUS_SESSION_BUS_ADDRESS="$NAC_BUS" \
            NAC_RT_SCREEN=all NAC_RT_SCREEN_DEBUG=0 NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
            NAC_RT_COMPOSE=0 NAC_RT_STATUSBAR_SHOW=0 NAC_RT_WM_PLACE=0 \
            NAC_RT_PAYLOAD_MENU=0 NAC_RT_NAVIGATE=0 NAC_RT_WHDSHELL=0 \
            LD_LIBRARY_PATH=/tmp/nac-mesa-client LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri \
            EGL_PLATFORM=x11 DISPLAY=:0 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe \
            LD_PRELOAD=/tmp/nac/libNacStreamBridge.so \
            "$CLIMATE_BIN" -platform minimalegl >/tmp/nac-tile-apps/climate.log 2>&1 &
    )
    i=0
    while [ "$i" -lt "$AC_WAIT" ]; do
        owned "$CLIMATE_BUS" && return 0
        i=$((i + 1))
        sleep 1
    done
    echo "NAC_HOME_BAR_AC_LAUNCH_TIMEOUT bus=$CLIMATE_BUS wait=${AC_WAIT}s"
    return 1
}

climate_status() {
    if owned "$CLIMATE_BUS"; then
        echo "NAC_HOME_BAR_AC_STATUS owner=yes bus=$CLIMATE_BUS"
    else
        echo "NAC_HOME_BAR_AC_STATUS owner=no bus=$CLIMATE_BUS"
    fi
    if [ -x "$CLIMATE_BIN" ]; then
        echo "NAC_HOME_BAR_AC_BINARY present=yes path=$CLIMATE_BIN"
    else
        echo "NAC_HOME_BAR_AC_BINARY present=no path=$CLIMATE_BIN"
    fi
}

climate() {
    if owned "$CLIMATE_BUS"; then
        echo "NAC_HOME_BAR_AC_PATH via=domain owner=yes"
        climate_show
        return 0
    fi
    echo "NAC_HOME_BAR_AC_OWNER owned=no bus=$CLIMATE_BUS"
    if [ "${NAC_HOME_BAR_AC_LAUNCH:-0}" = 1 ]; then
        climate_launch && climate_show && return 0
    fi
    echo "NAC_HOME_BAR_AC_UNAVAILABLE bus=$CLIMATE_BUS path=$CLIMATE_PATH" \
         "reason=no_service_owner next=start_ClimateApplication_and_its_stream"
    return 1
}

case "$1" in
    tile)
        [ -n "$2" ] || { echo "NAC_HOME_BAR_USAGE tile <tile>"; exit 2; }
        tile "$2"
        ;;
    home) home_command ;;
    climate) climate ;;
    climate-status) climate_status ;;
    *)
        echo "NAC_HOME_BAR_USAGE: $0 tile <tile>|home|climate|climate-status"
        exit 2
        ;;
esac
