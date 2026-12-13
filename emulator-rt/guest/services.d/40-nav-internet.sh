#!/bin/sh
# 40-nav-internet.sh - W4 Navigation + Internet/Applications service hook.
#
# Sourced by emulator-rt/guest/rt-start.sh:start_service_hooks() after the real
# org.ovip.uifwk master is up and before/while the HMI and app lanes start.
# Everything here is a shipped binary or a D-Bus call to the shipped master;
# no QML, no pixel drawing, no shipped file is modified.
#
# Why: Navigation and Internet have no shipped domain show method
# (notes/SIX-TILE-SHOW-PATHS.md §4.4).  The stock show path is the master's
#   org.ovip.uifwk /ScreenManagerServer
#   org.ovip.uifwk.screenmanagerserver.requestShow(int32 sharedMemoryId)
# where sharedMemoryId is the slot index in the QSharedMemory registry keyed
# "shm.screens.uifwk.ovip".  nac_shm_show.c reads that registry with the
# verified 728-byte slot layout and sends requestShow.  nac-tile-apps.sh only
# prints NAC_TILE_APP_RECLICK_REQUIRED tile=apps|nav (it has no shm helper), so
# this hook watches that marker and performs the master show.
#
# Markers: NAC_MOCK_NET_* / NAC_MOCK_NAV_*.  Set NAC_MOCK_NAV_NET=0 to disable.
#
# Env knobs (all optional):
#   NAC_MOCK_NAV_NET=0            disable the whole hook
#   NAC_MOCK_NAV_STACK=0          do not start NavKitApp/GenKit/PositioningApp
#   NAC_MOCK_NAV_AUTOSTART=1      start NavigationApp at boot
#   NAC_MOCK_NET_AUTOSTART=1      start InternetApplication at boot
#   NAC_MOCK_NAV_NET_AUTOSHOW=1   requestShow the autostarted app at boot
#   NAC_MOCK_NAV_NET_HMI_WAIT=240 cap: wait for stock screen key or diagnostic swap
#   NAC_MOCK_NAV_NET_ENV_WAIT=240 cap: wait for Xvfb + eth0 10.0.2.15
#   NAC_MOCK_NAV_NET_XVFB=auto    display the env wait requires:
#                                 auto (default) = Xvfb, except when the
#                                   gal-shim marker is present (stock
#                                   wayland owns the display and
#                                   nac-xvfb.service is condition-skipped)
#                                 1 = always require Xvfb (legacy lane)
#                                 0 = never require it (stock wayland)
#   NAC_MOCK_NAV_NET_SHOW_WAIT=90 cap: wait for the app's registry slot
#   NAC_MOCK_NAV_NET_MAX_SLOTS=200 slots printed by a dump
#   NAC_MOCK_NAV_DATA=...         navengine data dir
#   NAC_MOCK_NAV_MAP=...          map base dir (GenKit map_base_path)

NAC_MOCK_NAV_NET=${NAC_MOCK_NAV_NET:-${NAC_RT_MOCK_NAV_NET:-1}}
NAC_MOCK_NAV_STACK=${NAC_MOCK_NAV_STACK:-${NAC_RT_MOCK_NAV_STACK:-1}}
NAC_MOCK_NAV_AUTOSTART=${NAC_MOCK_NAV_AUTOSTART:-${NAC_RT_MOCK_NAV_AUTOSTART:-0}}
NAC_MOCK_NET_AUTOSTART=${NAC_MOCK_NET_AUTOSTART:-${NAC_RT_MOCK_NET_AUTOSTART:-0}}
NAC_MOCK_NAV_NET_AUTOSHOW=${NAC_MOCK_NAV_NET_AUTOSHOW:-${NAC_RT_MOCK_NAV_NET_AUTOSHOW:-0}}
NAC_MOCK_NET_CONNMAN=${NAC_MOCK_NET_CONNMAN:-1}
NAC_MOCK_NET_WIFI_MOCK=${NAC_MOCK_NET_WIFI_MOCK:-1}
NAC_MOCK_NET_WIFI_REAL=${NAC_MOCK_NET_WIFI_REAL:-0}
# The host forwarder (tools/qemu_rt3.py) prefixes its whitelist with NAC_RT_;
# accept both spellings so the documented NAC_MOCK_* host knobs work.
if [ "$NAC_MOCK_NAV_NET" != "1" ]; then
    return 0
fi
# The loader contract is "return promptly". Nothing below this line may wait in
# the sourced shell: every wait/watcher/worker is started in a background
# subshell at the bottom of this file.
echo "NAC_MOCK_NET_HOOK_SOURCED=1"
echo "NAC_MOCK_NAV_HOOK_SOURCED=1"

NAC_MOCK_W4_DIR=${NAC_MOCK_W4_DIR:-/tmp/nac-mock-nav-net}
NAC_MOCK_W4_LOG=${NAC_MOCK_W4_LOG:-/tmp/nac-mock-nav-net.log}
NAC_MOCK_NAV_DATA=${NAC_MOCK_NAV_DATA:-/media/datastore_rw/nav/navengine}
NAC_MOCK_NAV_MAP=${NAC_MOCK_NAV_MAP:-/media/nav/map}
NAC_MOCK_NAV_NET_HMI_WAIT=${NAC_MOCK_NAV_NET_HMI_WAIT:-240}
NAC_MOCK_NAV_NET_ENV_WAIT=${NAC_MOCK_NAV_NET_ENV_WAIT:-240}
NAC_MOCK_NAV_NET_SHOW_WAIT=${NAC_MOCK_NAV_NET_SHOW_WAIT:-90}
NAC_MOCK_NAV_NET_MAX_SLOTS=${NAC_MOCK_NAV_NET_MAX_SLOTS:-200}
NAC_MOCK_NAV_STACK=${NAC_MOCK_NAV_STACK:-1}
NAC_MOCK_NAV_AUTOSTART=${NAC_MOCK_NAV_AUTOSTART:-0}
NAC_MOCK_NET_AUTOSTART=${NAC_MOCK_NET_AUTOSTART:-0}
NAC_MOCK_NAV_NET_AUTOSHOW=${NAC_MOCK_NAV_NET_AUTOSHOW:-0}
# Display requirement of the environment wait (see nac_mock_w4_env_wait).
# NAC_STOCK_GAL_SHIM=1 boots the stock Wayland compositor and
# condition-skips nac-xvfb.service on purpose (build_gal_shim_overlay.py
# packs ConditionPathExists=!/run/nac-full/with-gal-shim on that unit and
# scopes the 1:1 libGAL shim to wayland.service), so /tmp/.X11-unix/X0 is
# never created in that lane. Requiring it spent the whole 240 s cap before
# the net/nav hooks were ready on every shim run. The marker is the in-guest
# fact; the two paths are overridable for tests only.
NAC_MOCK_NAV_NET_XVFB=${NAC_MOCK_NAV_NET_XVFB:-auto}
NAC_MOCK_W4_SHIM_MARKER=${NAC_MOCK_W4_SHIM_MARKER:-/run/nac-full/with-gal-shim}
NAC_MOCK_W4_X11_SOCKET=${NAC_MOCK_W4_X11_SOCKET:-/tmp/.X11-unix/X0}

# The helper lives next to this hook in the initramfs payload.
NAC_MOCK_W4_SO=${NAC_MOCK_W4_SO:-/tmp/nac/services.d/libNacShmShow.so}
if [ ! -e "$NAC_MOCK_W4_SO" ] && [ -e /tmp/nac/libNacShmShow.so ]; then
    NAC_MOCK_W4_SO=/tmp/nac/libNacShmShow.so
fi

nac_mock_w4_bus=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}
DBUS_SYSTEM_BUS_ADDRESS=$nac_mock_w4_bus
DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-$nac_mock_w4_bus}
export DBUS_SYSTEM_BUS_ADDRESS DBUS_SESSION_BUS_ADDRESS

mkdir -p "$NAC_MOCK_W4_DIR" 2>/dev/null

# Qt's QSharedMemory SysV key file: /tmp/qipc_sharedmemory_<safe key><sha1 hex>
# (QSharedMemoryPrivate::makePlatformSafeKey). The glob covers TMPDIR choices.
nac_mock_w4_keyfile() {
    for f in /tmp/qipc_sharedmemory_shmscreensuifwkovip* \
             "${TMPDIR:-/nonexistent}"/qipc_sharedmemory_shmscreensuifwkovip*; do
        [ -e "$f" ] || continue
        echo "$f"
        return 0
    done
    return 1
}

# One helper invocation. Markers go to the console (stderr is unbuffered).
nac_mock_w4_shm() {   # action name prefer wait
    keyfile=$(nac_mock_w4_keyfile)
    NAC_SHMSHOW_ACTION="$1" \
    NAC_SHMSHOW_NAME="$2" \
    NAC_SHMSHOW_PREFER="${3:-}" \
    NAC_SHMSHOW_WAIT_SECS="${4:-0}" \
    NAC_SHMSHOW_KEYFILE="$keyfile" \
    NAC_SHMSHOW_ALL="${NAC_MOCK_NAV_NET_DUMP:-0}" \
    NAC_SHMSHOW_MAX_SLOTS="$NAC_MOCK_NAV_NET_MAX_SLOTS" \
    LD_PRELOAD="$NAC_MOCK_W4_SO" /bin/busybox true
}

nac_mock_w4_owned() {
    dbus-send --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null \
        | grep -q 'boolean true'
}

# Which owner the WiFi bus name gets. NAC_WIFI_MOCK is the G6 switch that
# qemu_rt3 actually forwards; NAC_MOCK_NET_WIFI_MOCK is the historic local knob
# and is NOT forwarded, so a run plan must never rely on it:
#   NAC_WIFI_MOCK=1 -> typed  (41-wifi-mock.sh owns the name)
#   NAC_WIFI_MOCK=0 -> off    (explicit control: no owner, no legacy stub)
#   unset           -> legacy (the historic empty-reply stub, unchanged)
nac_mock_wifi_mode() {
    case "${NAC_WIFI_MOCK:-}" in
        1) echo typed ;;
        0) echo off ;;
        *) if [ "${NAC_MOCK_NET_WIFI_MOCK:-1}" = "1" ]; then
               echo legacy
           else
               echo off
           fi ;;
    esac
}

# InternetApplication does not initialize its HMI objects (and therefore never
# registers a screen in shm.screens.uifwk.ovip) until the connection service is
# present. Start the shipped connman pieces before any app:
#   /usr/sbin/connmand  -> net.connman
#   /usr/bin/ovip/Conn/ConnmanAuthAgent -> auth agent
#   /usr/sbin/wifimgr   -> best effort; needs the CSR/unifi1 hardware
# The stock unit passes -c /etc/connman/main.conf (a symlink into /Data/mnt-wt);
# create that RAM path so connmand can read it.
nac_mock_w4_net_stack() {
    [ "$NAC_MOCK_NET_CONNMAN" = "1" ] || { echo "NAC_MOCK_NET_CONNMAN=skipped"; return 0; }
    # connmand opens /var/lib/connman and /var/run/connman. The shipped rootfs
    # has an empty /var, so create the full chain (and the main.conf symlink
    # target under /Data/mnt-wt) in RAM/rootfs before starting it.
    mkdir -p /var /var/lib /var/lib/connman /var/lib/connman/defaultData \
             /var/run /var/run/connman \
             /Data/mnt-wt/connman/defaultData 2>/dev/null
    if [ ! -f /Data/mnt-wt/connman/defaultData/main.conf ]; then
        printf '[General]\n' > /Data/mnt-wt/connman/defaultData/main.conf 2>/dev/null
    fi
    if [ ! -e /etc/connman/main.conf ]; then
        mkdir -p /etc/connman 2>/dev/null
        printf '[General]\n' > /etc/connman/main.conf 2>/dev/null
    fi
    if [ -x /usr/sbin/connmand ] && ! pidof connmand >/dev/null 2>&1; then
        ( /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp \
            DBUS_SYSTEM_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
            DBUS_SESSION_BUS_ADDRESS="$DBUS_SESSION_BUS_ADDRESS" \
            /usr/sbin/connmand -n -r \
              --nodevice=usb_eth0,eth0,eth1,eth_trace,unifi1,conti_pan,usb_atb2_cn \
              -c /etc/connman/main.conf >"$NAC_MOCK_W4_DIR/connmand.log" 2>&1 & )
        echo "NAC_MOCK_NET_CONNMAN launch=connmand"
    fi
    n=0
    while [ "$n" -lt 20 ]; do
        if nac_mock_w4_owned net.connman; then
            echo "NAC_MOCK_NET_CONNMAN=ready wait=${n}s"
            break
        fi
        n=$((n+1)); sleep 1
    done
    nac_mock_w4_owned net.connman || echo "NAC_MOCK_NET_CONNMAN=fail"
    if [ -x /usr/bin/ovip/Conn/ConnmanAuthAgent ] && ! pidof ConnmanAuthAgent >/dev/null 2>&1; then
        ( /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp \
            DBUS_SYSTEM_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
            DBUS_SESSION_BUS_ADDRESS="$DBUS_SESSION_BUS_ADDRESS" \
            /usr/bin/ovip/Conn/ConnmanAuthAgent >"$NAC_MOCK_W4_DIR/connman-auth.log" 2>&1 & )
        echo "NAC_MOCK_NET_CONNMAN_AUTH launch=ConnmanAuthAgent"
    fi
    wifi_mode=$(nac_mock_wifi_mode)
    if [ "$wifi_mode" = "off" ]; then
        # Explicit control (NAC_WIFI_MOCK=0): no WiFi owner at all, so Run A
        # of the G6 A/B is a real no-owner baseline instead of silently
        # keeping the legacy empty-reply stub.
        echo "NAC_MOCK_NET_WIFI_MOCK=skipped reason=explicit_off"
    elif [ -e /tmp/nac/services.d/libNacWifiMock.so ]; then
        # The copy in services.d is the PRE-TYPED stub (it answered every call
        # with an empty method_return, which no typed client can consume).
        # 41-wifi-mock.sh launches the typed build when NAC_WIFI_MOCK=1; starting
        # the stub first would either race it or keep the name, so this branch
        # is skipped in that case and the typed mock owns the name.
        if [ "$wifi_mode" = "typed" ]; then
            echo "NAC_MOCK_NET_WIFI_MOCK=yield typed=41-wifi-mock.sh"
        elif [ -f /tmp/nac-wifi-mock.pid ] &&
           kill -0 "$(cat /tmp/nac-wifi-mock.pid 2>/dev/null)" 2>/dev/null; then
            echo "NAC_MOCK_NET_WIFI_MOCK=already"
        else
            ( LD_PRELOAD=/tmp/nac/services.d/libNacWifiMock.so \
                /bin/busybox sleep 86400 >"$NAC_MOCK_W4_DIR/wifi-mock.log" 2>&1 & \
              echo $! >/tmp/nac-wifi-mock.pid )
            echo "NAC_MOCK_NET_WIFI_MOCK launch=libNacWifiMock.so"
        fi
        n=0
        while [ "$n" -lt 10 ]; do
            if nac_mock_w4_owned com.contiautomotive.WIFI.MgrService; then
                echo "NAC_MOCK_NET_WIFI_MOCK=ready wait=${n}s"
                break
            fi
            n=$((n+1)); sleep 1
        done
        nac_mock_w4_owned com.contiautomotive.WIFI.MgrService \
            || echo "NAC_MOCK_NET_WIFI_MOCK=fail"
    fi
    if [ "$NAC_MOCK_NET_WIFI_REAL" = "1" ] && [ -x /usr/sbin/wifimgr ] && \
       ! pidof wifimgr >/dev/null 2>&1; then
        ( /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp \
            DBUS_SYSTEM_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
            DBUS_SESSION_BUS_ADDRESS="$DBUS_SESSION_BUS_ADDRESS" \
            /usr/sbin/wifimgr >"$NAC_MOCK_W4_DIR/wifimgr.log" 2>&1 & )
        echo "NAC_MOCK_NET_WIFI launch=wifimgr (hardware may be absent)"
    fi
}

# Start one real app through the stock on-demand launcher (same command the
# host tile router uses). Its output is appended to the shared launcher log.
nac_mock_w4_start() {   # tile
    [ -x /tmp/nac/nac-tile-apps.sh ] || return 1
    echo "NAC_MOCK_${2:-APP}_START tile=$1 via=nac-tile-apps.sh"
    ( sh /tmp/nac/nac-tile-apps.sh start "$1" 2>&1 | tee -a /tmp/nac-tile-apps.log ) &
}

# Show one tile by asking the master for the registered screen id.
nac_mock_w4_show() {   # tile pattern prefer [app-name]
    printf 'NAC_MOCK_SHOW_REQUEST tile=%s pattern=%s\n' "$1" "$2"
    if [ ! -e "$NAC_MOCK_W4_SO" ]; then
        echo "NAC_MOCK_SHOW_FAIL tile=$1 reason=no_helper path=$NAC_MOCK_W4_SO"
        return 1
    fi
    nac_mock_w4_shm show "$2" "${3:-}" "$NAC_MOCK_NAV_NET_SHOW_WAIT"
    rc=$?
    if [ "$rc" != 0 ]; then
        # The screen name pattern did not match. Fall back to the registered
        # application name (QCoreApplication::applicationName in slot+1).
        if [ -n "${4:-}" ]; then
            echo "NAC_MOCK_SHOW_FALLBACK tile=$1 app=$4"
            NAC_MOCK_W4_APP="$4" nac_mock_w4_shm_app "$4"
            rc=$?
        fi
    fi
    if [ "$rc" = 0 ]; then
        echo "NAC_MOCK_SHOW_OK tile=$1 pattern=$2"
    else
        echo "NAC_MOCK_SHOW_FAIL tile=$1 pattern=$2 rc=$rc"
    fi
    return "$rc"
}

nac_mock_w4_shm_app() {   # app-name
    keyfile=$(nac_mock_w4_keyfile)
    NAC_SHMSHOW_ACTION=show \
    NAC_SHMSHOW_NAME='' \
    NAC_SHMSHOW_APP="$1" \
    NAC_SHMSHOW_WAIT_SECS=30 \
    NAC_SHMSHOW_KEYFILE="$keyfile" \
    NAC_SHMSHOW_ALL=0 \
    LD_PRELOAD="$NAC_MOCK_W4_SO" /bin/busybox true
}

nac_mock_w4_show_id() {   # sharedMemoryId
    keyfile=$(nac_mock_w4_keyfile)
    NAC_SHMSHOW_ACTION=show \
    NAC_SHMSHOW_ID="$1" \
    NAC_SHMSHOW_KEYFILE="$keyfile" \
    LD_PRELOAD="$NAC_MOCK_W4_SO" /bin/busybox true
    echo "NAC_MOCK_SHOW_ID id=$1"
}

# Wait for one log occurrence, then show. Counts are kept in the state dir so a
# marker already present at boot is not shown twice.
nac_mock_w4_seen() {   # tile
    f="$NAC_MOCK_W4_DIR/seen-$1"
    [ -f "$f" ] && cat "$f" || echo 0
}

nac_mock_w4_stage_nav_map() {
    # The stock update does not carry /media/nav/map/PSA.NKS. The SWL payload
    # ships a 16 KB placeholder map (nav-app-data-resource.tar.gz):
    #   ./media/nav/map/PSA.NKS
    #   ./media/nav/mapupdates/
    # Extract it into / (the tar paths are ./media/...), so GenKit/NavKit can
    # open the map base path instead of failing the ConditionPathExists check.
    if [ -f /tmp/nac/assets/nav-app-data-resource.tar.gz ]; then
        /bin/busybox tar -xzf /tmp/nac/assets/nav-app-data-resource.tar.gz -C / 2>/dev/null
        echo "NAC_MOCK_NAV_MAP_STAGE=tar source=/tmp/nac/assets/nav-app-data-resource.tar.gz"
    else
        echo "NAC_MOCK_NAV_MAP_STAGE=missing source=/tmp/nac/assets/nav-app-data-resource.tar.gz"
    fi
}

nac_mock_w4_nav_stack() {
    # Navigation support stack (stock layout from the systemd units). Started
    # lazily: boot stays as fast as before, and the stack is brought up when a
    # nav show is requested (or at boot when NAC_MOCK_NAV_AUTOSTART=1).
    [ "$NAC_MOCK_NAV_STACK" = 1 ] || return 0
    mkdir -p "$NAC_MOCK_NAV_DATA/etc" "$NAC_MOCK_NAV_DATA/positioning/settings" \
             "$NAC_MOCK_NAV_DATA/positioning/logs" 2>/dev/null
    cp -a /etc/navkit/. "$NAC_MOCK_NAV_DATA/etc/" 2>/dev/null
    nac_mock_w4_stage_nav_map
    if [ -f "$NAC_MOCK_NAV_MAP/PSA.NKS" ]; then
        echo "NAC_MOCK_NAV_MAP=present dir=$NAC_MOCK_NAV_MAP"
    else
        echo "NAC_MOCK_NAV_MAP=missing path=$NAC_MOCK_NAV_MAP/PSA.NKS (stock nav map, not in the update)"
        mkdir -p "$NAC_MOCK_NAV_MAP/current" 2>/dev/null
    fi
    if [ -x /usr/bin/NavKitApp ] && ! pidof NavKitApp >/dev/null 2>&1; then
        ( cd "$NAC_MOCK_NAV_DATA" && \
          env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp LC_ALL=C OPENSSL_CONF=/usr/lib/ssl/openssl.cnf \
            NAVKIT_REFLECTION_PORT=uds:///run/navkit \
            /usr/bin/NavKitApp >"$NAC_MOCK_W4_DIR/navkit.log" 2>&1 & )
        echo "NAC_MOCK_NAV_STACK launch=NavKitApp"
    fi
    sleep 2
    if [ -x /usr/bin/GenKit ] && ! pidof GenKit >/dev/null 2>&1; then
        ( cd "$NAC_MOCK_NAV_DATA/etc" && \
          env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp LC_ALL=C OPENSSL_CONF=/usr/lib/ssl/openssl.cnf \
            /usr/bin/GenKit -c deauville-genkit-config.xml \
            >"$NAC_MOCK_W4_DIR/genkit.log" 2>&1 & )
        echo "NAC_MOCK_NAV_STACK launch=GenKit"
    fi
    if [ -x /usr/bin/PositioningApp ] && ! pidof PositioningApp >/dev/null 2>&1; then
        ( cd "$NAC_MOCK_NAV_DATA/etc" && \
          env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp LC_ALL=C LD_LIBRARY_PATH=/usr/lib/navkit \
            /usr/bin/PositioningApp -c "$NAC_MOCK_NAV_DATA/etc/positioning.xml" \
            >"$NAC_MOCK_W4_DIR/positioning.log" 2>&1 & )
        echo "NAC_MOCK_NAV_STACK launch=PositioningApp"
    fi
    if nac_mock_w4_owned org.genivi.navigationcore.MapMatchedPosition; then
        echo "NAC_MOCK_NAV_STACK ready=MapMatchedPosition"
    else
        echo "NAC_MOCK_NAV_STACK pending=MapMatchedPosition"
    fi
}


nac_mock_w4_watch() {
    tile=$1
    pattern=$2
    prefer=$3
    appname=$4
    log=/tmp/nac-tile-apps.log
    while :; do
        n=0
        [ -f "$log" ] && n=$(grep -c "NAC_TILE_APP_RECLICK_REQUIRED tile=$tile" "$log" 2>/dev/null)
        seen=$(nac_mock_w4_seen "$tile")
        if [ "${n:-0}" -gt "${seen:-0}" ] 2>/dev/null; then
            echo "$n" >"$NAC_MOCK_W4_DIR/seen-$tile"
            echo "NAC_MOCK_TRIGGER tile=$tile source=nac-tile-apps.log count=$n"
            [ "$tile" = nav ] && nac_mock_w4_nav_stack
            nac_mock_w4_show "$tile" "$pattern" "$prefer" "$appname"
        fi
        sleep 2
    done
}

nac_mock_w4_trigger_loop() {
    # Accept an explicit trigger file: one tile name per line.
    while :; do
        if [ -f "$NAC_MOCK_W4_DIR/trigger" ]; then
            while read -r tile pattern prefer; do
                [ -n "$tile" ] || continue
                case "$tile" in
                    apps) nac_mock_w4_show apps "${pattern:-INTERNET_}" "${prefer:-0005}" InternetApplication ;;
                    appsdump) NAC_MOCK_NAV_NET_DUMP=1 nac_mock_w4_shm dump '' '' 0 ;;
                    dump) NAC_MOCK_NAV_NET_DUMP=1 nac_mock_w4_shm dump '' '' 0 ;;
                    id) nac_mock_w4_show_id "$pattern" ;;
                    nav) nac_mock_w4_nav_stack; nac_mock_w4_show nav "${pattern:-NAVIGATION_}" "${prefer:-0001}" NavigationApp ;;
                    *) echo "NAC_MOCK_TRIGGER_UNKNOWN tile=$tile" ;;
                esac
            done <"$NAC_MOCK_W4_DIR/trigger"
            : >"$NAC_MOCK_W4_DIR/trigger"
        fi
        sleep 2
    done
}

# Is an X server part of this lane's display path?
#   0 (true)  -> Xvfb is expected; legacy hmi/combined behaviour, unchanged
#   1 (false) -> the stock Wayland compositor owns the display and
#                nac-xvfb.service is condition-skipped (gal-shim lane)
nac_mock_w4_xvfb_required() {
    case "${NAC_MOCK_NAV_NET_XVFB:-auto}" in
        0) return 1 ;;
        1) return 0 ;;
    esac
    if [ -e "${NAC_MOCK_W4_SHIM_MARKER:-/run/nac-full/with-gal-shim}" ]; then
        return 1
    fi
    return 0
}

# 1) Bounded wait for the display and for the slirp network address. The
#    legacy lane (NAC_MOCK_NAV_NET_XVFB=1, or auto without the gal-shim marker)
#    keeps the original contract exactly: the loop breaks only when
#    /tmp/.X11-unix/X0 exists AND eth0 answers 10.0.2.15, and the marker stays
#    "NAC_MOCK_NET_ENV_READY xvfb=<0|1> net=<0|1> wait=<n>s".
#    In the stock-wayland lane Xvfb is intentionally absent, so requiring its
#    socket burned the full 240 s cap on every shim run; the display half of the
#    requirement is already satisfied by the compositor there and the marker
#    reports it as xvfb=n/a instead of claiming a socket that must not exist.
nac_mock_w4_env_wait() {
    xneed=1
    nac_mock_w4_xvfb_required || xneed=0
    if [ "$xneed" = 1 ]; then
        xstate=0
    else
        xstate=n/a
        echo "NAC_MOCK_NET_ENV_DISPLAY mode=stock-wayland xvfb=skipped reason=with-gal-shim"
    fi
    i=0
    while [ "$i" -lt "$NAC_MOCK_NAV_NET_ENV_WAIT" ]; do
        xok=0; nok=0
        if [ "$xneed" = 1 ]; then
            if [ -S "${NAC_MOCK_W4_X11_SOCKET:-/tmp/.X11-unix/X0}" ]; then
                xok=1
            fi
            xstate=$xok
        else
            # The stock compositor owns the display: the X half is satisfied.
            xok=1
        fi
        if ifconfig eth0 2>/dev/null | grep -q '10\.0\.2\.15'; then nok=1; fi
        if [ "$xok" = 1 ] && [ "$nok" = 1 ]; then
            break
        fi
        i=$((i+1))
        sleep 1
    done
    echo "NAC_MOCK_NET_ENV_READY xvfb=$xstate net=$nok wait=${i}s"
}

nac_mock_w4_worker() {
    echo "NAC_MOCK_NET_HOOK=1"
    echo "NAC_MOCK_NAV_HOOK=1"
    echo "NAC_MOCK_NET_HELPER=$NAC_MOCK_W4_SO"

    # Start the on-demand triggers first: a carousel click can arrive while the
    # HMI/first-swap wait below is still running.
    nac_mock_w4_watch apps INTERNET_ 0005 InternetApplication &
    nac_mock_w4_watch nav NAVIGATION_ 0001 NavigationApp &
    nac_mock_w4_trigger_loop &
    echo "NAC_MOCK_NET_WATCH=apps,nav"

    # 1) wait for the display and the slirp network (hmi mode brings them up
    #    after the hooks; combined mode before them). See nac_mock_w4_env_wait.
    nac_mock_w4_env_wait

    # Connection stack must be up before InternetApplication: the app does not
    # create its HMI objects/register screens while net.connman is absent.
    echo "NAC_MOCK_NET_STACK=begin"
    nac_mock_w4_net_stack
    echo "NAC_MOCK_NET_STACK=end"

    # Stock Wayland has no diagnostic EGL hook log. The next step
    # consumes the screen key. Its existence says nothing about pixels,
    # occupied slots or internal application runup.
    i=0
    source=egl
    [ ! -e "$NAC_MOCK_W4_SHIM_MARKER" ] || source=screen_key
    while :; do
        if [ "$source" = screen_key ]; then
            if nac_mock_w4_keyfile >/dev/null; then
                echo "NAC_MOCK_NET_KEY_FOUND wait=${i}s source=$source"
                source=
                break
            fi
        elif grep -q 'NAC_RT_HOOK_eglSwapBuffers' /tmp/nac-combined-hmi.log \
                /tmp/nac-rt-hmi.log 2>/dev/null; then
            break
        fi
        if [ "$i" -ge "$NAC_MOCK_NAV_NET_HMI_WAIT" ]; then
            echo "NAC_MOCK_NET_HMI_TIMEOUT wait=${i}s source=$source"
            source=
            break
        fi
        i=$((i+1))
        sleep 1
    done
    if [ -n "$source" ]; then
        echo "NAC_MOCK_NET_HMI_READY wait=${i}s source=$source"
    fi

    # The master name must be owned before InternetApplication can complete its
    # broker/session path. The ProfileManagement mock (hmi-start.sh, default on)
    # is the current isolated trigger for org.ovip.uifwk.
    if nac_mock_w4_owned org.ovip.uifwk; then
        echo "NAC_MOCK_NET_MASTER_OWNER=1 name=org.ovip.uifwk"
    else
        echo "NAC_MOCK_NET_MASTER_OWNER=0 name=org.ovip.uifwk"
    fi

    keyfile=$(nac_mock_w4_keyfile)
    echo "NAC_MOCK_NET_KEYFILE=${keyfile:-missing}"
    if [ "${NAC_MOCK_NAV_NET_DUMP:-0}" = 1 ] && [ -e "$NAC_MOCK_W4_SO" ]; then
        NAC_MOCK_NAV_NET_DUMP=1 nac_mock_w4_shm dump '' '' 0
    fi

    # 3) Navigation data staging is cheap; the NDS map is the documented
    #    missing blob. NavKitApp/GenKit/PositioningApp are started lazily by
    #    nac_mock_w4_nav_stack (on a nav show/autostart) so a boot that never
    #    touches Nav stays as fast as before.
    if [ "$NAC_MOCK_NAV_STACK" = 1 ]; then
        mkdir -p "$NAC_MOCK_NAV_DATA/etc" "$NAC_MOCK_NAV_DATA/positioning/settings" \
                 "$NAC_MOCK_NAV_DATA/positioning/logs" 2>/dev/null
        cp -a /etc/navkit/. "$NAC_MOCK_NAV_DATA/etc/" 2>/dev/null
        nac_mock_w4_stage_nav_map
        echo "NAC_MOCK_NAV_STAGE dir=$NAC_MOCK_NAV_DATA/etc"
        if [ -f "$NAC_MOCK_NAV_MAP/PSA.NKS" ]; then
            echo "NAC_MOCK_NAV_MAP=present dir=$NAC_MOCK_NAV_MAP"
        else
            echo "NAC_MOCK_NAV_MAP=missing path=$NAC_MOCK_NAV_MAP/PSA.NKS (stock nav map, not in the update)"
            mkdir -p "$NAC_MOCK_NAV_MAP/current" 2>/dev/null
        fi
    else
        echo "NAC_MOCK_NAV_STACK=skipped"
    fi

    # 4) optional boot-time starts for focused witness runs. The tile router
    #    normally starts the apps on a carousel click; these knobs only make
    #    the same shipped app warm before the click.
    if [ "$NAC_MOCK_NET_AUTOSTART" = 1 ]; then
        nac_mock_w4_start apps NET
    fi
    if [ "$NAC_MOCK_NAV_AUTOSTART" = 1 ]; then
        nac_mock_w4_nav_stack
        nac_mock_w4_start nav NAV
    fi
    if [ "$NAC_MOCK_NAV_NET_AUTOSHOW" = 1 ]; then
        [ "$NAC_MOCK_NET_AUTOSTART" = 1 ] && nac_mock_w4_show apps INTERNET_ 0005 InternetApplication
        [ "$NAC_MOCK_NAV_AUTOSTART" = 1 ] && nac_mock_w4_show nav NAVIGATION_ 0001 NavigationApp
    fi

    # Keep the worker (and its watch/trigger children) alive.
    wait
}

(
    nac_mock_w4_worker
) </dev/null >"$NAC_MOCK_W4_LOG" 2>&1 &
echo "NAC_MOCK_NET_WORKER_PID=$!"
# Mirror the worker log to the console from a second detached process. The
# sourced hook itself never runs a pipeline or a wait: it only forks these two
# background processes and returns. `tail -n +1 -f` also prints lines the
# worker wrote before tail started.
(
    trap '' HUP
    tail -n +1 -f "$NAC_MOCK_W4_LOG" 2>/dev/null
) </dev/null &
echo "NAC_MOCK_NET_TAIL_PID=$!"
echo "NAC_MOCK_NAV_NET_LOG=$NAC_MOCK_W4_LOG"
echo "NAC_MOCK_NET_HOOK_RETURN=1"
return 0
