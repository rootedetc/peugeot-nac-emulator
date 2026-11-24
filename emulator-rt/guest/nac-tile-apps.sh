#!/bin/sh
# nac-tile-apps.sh — on-demand real app launcher/show for the combined lane.
#
# Usage: nac-tile-apps.sh start|show|kill|stopall|list [tile]
#   tile: media nav settings phone apps drive
#
# Every app is the SHIPPED binary, launched with the same environment the
# proven app lane uses (rt-start.sh `app` branch). This script does not draw
# anything; it only starts the real process and drives the stock show path.
# RAM/disposable only: binaries from the read-only rootfs, logs under /tmp.
#
# The combined lane's HMI must run with NAC_RT_PAYLOAD_MENU=0 and
# NAC_RT_NAVIGATE=0 so a host click keeps the raw stock mouse path.
#
# Ports match tools/nac_tile_router.py: HMI 5555, media 5556, nav 5557,
# settings 5558, phone 5559, apps 5560, drive 5561. The host viewer binds one
# listener per stream before boot; an app started later connects to its port.
#
# Env knobs: NAC_TILE_MAX_APPS (default 2, LRU eviction), NAC_TILE_WAIT_SECS
# (default 240, wait for the app's bus name), NAC_TILE_APPS_LOG (default
# /tmp/nac-tile-apps.log for wrapper messages).

NAC_BUS=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}
# The extra.cmd channel runs in the initramfs shell, which does not inherit
# rt-start.sh's exports: point libdbus at the private system bus explicitly.
DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-$NAC_BUS}
DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-$NAC_BUS}
export DBUS_SYSTEM_BUS_ADDRESS DBUS_SESSION_BUS_ADDRESS
work=/tmp/nac-tile-apps
reg=$work/registry
mkdir -p "$work" 2>/dev/null
MAX_APPS=${NAC_TILE_MAX_APPS:-2}
WAIT_SECS=${NAC_TILE_WAIT_SECS:-240}
NB=com.ovip.interHMI.Communication

# tile port binary
PORTS='media 5556 /usr/bin/ovip/Media/MediaApp
nav 5557 /usr/bin/ovip/Nav/NavigationApp
settings 5558 /usr/bin/ovip/Settings/SettingsApp
phone 5559 /usr/bin/ovip/Conn/PhoneApplication
apps 5560 /usr/bin/ovip/Conn/InternetApplication
drive 5561 /usr/bin/ovip/Vehicle/DriveApplication/DriveApplication'

field() {   # tile port|bin|name
    echo "$PORTS" | while read -r t p b; do
        [ "$t" = "$1" ] || continue
        case "$2" in
            port) echo "$p" ;;
            bin)  echo "$b" ;;
            name) echo "${b##*/}" ;;
        esac
    done
}

app_pid() {
    p=$(/bin/busybox pidof "${1##*/}" 2>/dev/null)
    echo "${p%% *}"
}

wait_owner() {   # bus seconds
    i=0
    while [ "$i" -lt "$2" ]; do
        dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null \
            | grep -q 'boolean true' && return 0
        i=$((i+1))
        sleep 1
    done
    return 1
}

owned() {   # bus -> 0 if currently owned
    dbus-send --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null \
        | grep -q 'boolean true'
}

broker() {   # bus appid
    dbus-send --system --dest="$1" --type=signal /Public/Broker \
        org.ovip.uifwk.clientbroker.sgnShowMainScreen "string:$2" uint32:0 2>/dev/null
    echo "NAC_TILE_APP_BROKER bus=$1 appid=$2"
}

domain() {   # bus path iface.method
    dbus-send --system --print-reply --reply-timeout=5000 --dest="$1" "$2" "$3" 2>/dev/null \
        | head -3
    echo "NAC_TILE_APP_DOMAIN bus=$1 method=$3"
}

evict_one() {   # tile-to-keep
    victim=
    while IFS= read -r v; do
        [ -z "$v" ] && continue
        [ "$v" = "$1" ] && continue
        victim=$v
        break
    done < "$reg"
    [ -n "$victim" ] || return 0
    p=$(app_pid "$(field "$victim" bin)")
    [ -n "$p" ] && kill "$p" 2>/dev/null
    grep -v "^$victim$" "$reg" > "$reg.new" 2>/dev/null
    mv "$reg.new" "$reg" 2>/dev/null
    rm -f "$work/$victim.pid" 2>/dev/null
    echo "NAC_TILE_APP_EVICT tile=$victim pid=$p"
}

start_one() {   # tile
    t=$1
    bin=$(field "$t" bin)
    port=$(field "$t" port)
    [ -n "$bin" ] || { echo "NAC_TILE_APP_UNKNOWN tile=$t"; return 2; }
    [ -x "$bin" ] || { echo "NAC_TILE_APP_START_FAIL tile=$t reason=no_binary path=$bin"; return 1; }
    if [ -n "$(app_pid "$bin")" ]; then
        echo "NAC_TILE_APP_ALREADY tile=$t pid=$(app_pid "$bin")"
        return 0
    fi
    count=0
    [ -f "$reg" ] && count=$(/bin/busybox wc -l < "$reg")
    if [ "$count" -ge "$MAX_APPS" ]; then evict_one "$t"; fi
    echo "$t" >> "$reg"
    (
        cd "${bin%/*}" 2>/dev/null || cd /
        /bin/busybox env -i \
            PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp XDG_CACHE_HOME=/tmp/nac-qtcache/apps/"$t" \
            QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1 \
            QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework \
            QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic \
            OVIP_UIFWK_WELCOME_ANIMATION=0 OVIP_UIFWK_DUMP_QML_TREE=1 \
            DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" DBUS_SESSION_BUS_ADDRESS="$NAC_BUS" \
            NAC_RT_DBUS_TRACE=0 NAC_RT_STREAM=10.0.2.2:"$port" \
            NAC_RT_W=${NAC_RT_W:-1920} NAC_RT_H=${NAC_RT_H:-720} \
            NAC_RT_SCREEN=all NAC_RT_SCREEN_DEBUG=0 NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
            NAC_RT_PEUGEOT_WELCOME=0 NAC_RT_CAROUSEL_TEST=0 NAC_RT_CAROUSEL_KEEP_OPEN=0 \
            NAC_RT_SUPPRESS_ONOFF=0 NAC_RT_TRACE_HMI=0 NAC_RT_PAYLOAD_MENU=0 \
            NAC_RT_NAVIGATE=0 NAC_RT_WHDSHELL=0 NAC_RT_COMPOSE=0 \
            NAC_RT_STATUSBAR_SHOW=0 NAC_RT_WM_PLACE=0 \
            NAC_RT_PAYLOAD_RESTART=0 NAC_RT_EPOCH=0 \
            NAC_RT_APP_UNIT="$t" \
            LD_LIBRARY_PATH=/tmp/nac-mesa-client LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri \
            EGL_PLATFORM=x11 DISPLAY=:0 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe \
            LD_PRELOAD=/tmp/nac/libNacStreamBridge.so \
            "$bin" -platform minimalegl >"$work/$t.log" 2>&1
    ) &
    echo $! > "$work/$t.pid"
    echo "NAC_TILE_APP_LAUNCH tile=$t pid=$! port=$port bin=$bin"
}

show_one() {   # tile
    t=$1
    case "$t" in
    media)
        wait_owner $NB.MediaHMI "$WAIT_SECS" || { echo "NAC_TILE_APP_TIMEOUT tile=media bus=$NB.MediaHMI"; return 1; }
        broker $NB.MediaHMI MediaApp
        domain $NB.MediaHMI /com/ovip/interHMI/Communication/MediaHMI \
            $NB.MediaHMI.sltOpenMediaScreen
        ;;
    settings)
        wait_owner $NB.SettingsHMI "$WAIT_SECS" || { echo "NAC_TILE_APP_TIMEOUT tile=settings bus=$NB.SettingsHMI"; return 1; }
        broker $NB.SettingsHMI SettingsApp
        domain $NB.SettingsHMI /com/ovip/interHMI/Communication/SettingsHMI \
            $NB.SettingsHMI.sltRequestShowSettingsPrimaryPanel
        ;;
    drive)
        wait_owner com.ovip.hmi.DriveService "$WAIT_SECS" || { echo "NAC_TILE_APP_TIMEOUT tile=drive bus=com.ovip.hmi.DriveService"; return 1; }
        broker com.ovip.hmi.DriveService DriveApp
        domain com.ovip.hmi.DriveService /com/ovip/interHMI/Communication/DriveHMI \
            com.ovip.hmi.DriveHMIService.sltShowDriveScreen int32:0
        ;;
    phone)
        for b in org.conn.phone.app com.ovip.hmi.PhoneService; do
            if wait_owner "$b" 5; then broker "$b" PhoneApplication; return 0; fi
        done
        echo NAC_TILE_APP_NO_BUS tile=phone
        ;;
    apps)
        for b in com.ovip.hmi.InternetService com.ovip.hmi.internet.InternetDataService; do
            if wait_owner "$b" 5; then broker "$b" InternetApplication; return 0; fi
        done
        echo NAC_TILE_APP_NO_BUS tile=apps
        ;;
    nav)
        for b in org.ovip.NavigationApplicationService.INavigation \
                 com.ovip.NavigationApplicationService.INavigation; do
            if wait_owner "$b" 5; then broker "$b" NavigationApp; return 0; fi
        done
        echo NAC_TILE_APP_NO_BUS tile=nav
        ;;
    esac
    echo "NAC_TILE_APP_SHOW_SENT tile=$t"
}

case "$1" in
start|show)
    t=$2
    [ -n "$t" ] || { echo "NAC_TILE_APP_USAGE"; exit 2; }
    [ -n "$(field "$t" bin)" ] || { echo "NAC_TILE_APP_UNKNOWN tile=$t"; exit 2; }
    if [ "$1" = "start" ]; then
        # One starter at a time; the lock is RAM-only. The app itself outlives
        # this subshell (orphaned), which is intended.
        (
            if ! mkdir "$work/.lock" 2>/dev/null; then
                echo "NAC_TILE_APP_BUSY tile=$t"
                exit 0
            fi
            trap 'rmdir "$work/.lock" 2>/dev/null' EXIT INT TERM
            start_one "$t"
        )
        show_one "$t"
    else
        show_one "$t"
    fi
    ;;
kill)
    t=$2
    p=$(app_pid "$(field "$t" bin)")
    [ -n "$p" ] && kill "$p" 2>/dev/null
    grep -v "^$t$" "$reg" > "$reg.new" 2>/dev/null
    mv "$reg.new" "$reg" 2>/dev/null
    rm -f "$work/$t.pid"
    echo "NAC_TILE_APP_KILLED tile=$t pid=$p"
    ;;
stopall)
    for f in "$work"/*.pid; do
        [ -f "$f" ] || continue
        kill "$(cat "$f")" 2>/dev/null
        rm -f "$f"
    done
    for t in media nav settings phone apps drive; do
        p=$(app_pid "$(field "$t" bin)")
        [ -n "$p" ] && kill "$p" 2>/dev/null
    done
    : > "$reg"
    echo NAC_TILE_APPS_STOPPED
    ;;
list)
    echo NAC_TILE_APPS_REG
    cat "$reg" 2>/dev/null
    for t in media nav settings phone apps drive; do
        p=$(app_pid "$(field "$t" bin)")
        [ -n "$p" ] && echo "RUNNING tile=$t pid=$p port=$(field "$t" port)"
    done
    ;;
*)
    echo "NAC_TILE_APP_USAGE: $0 start|show|kill|stopall|list <tile>"
    exit 2
    ;;
esac
