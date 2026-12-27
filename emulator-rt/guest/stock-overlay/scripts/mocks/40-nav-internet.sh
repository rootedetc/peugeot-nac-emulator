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
#   NAC_MOCK_NET_CONNMAN=1        start the shipped connection stack (net.connman)
#   NAC_MOCK_NAV_NET_WORKER=1     0 = define the helpers and return (offline tests)

NAC_MOCK_NAV_NET=${NAC_MOCK_NAV_NET:-1}
if [ "$NAC_MOCK_NAV_NET" != "1" ]; then
    return 0
fi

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
NAC_MOCK_W4_NAV_MARKER=${NAC_MOCK_W4_NAV_MARKER:-/run/nac-full/with-nav-start}
NAC_MOCK_W4_X11_SOCKET=${NAC_MOCK_W4_X11_SOCKET:-/tmp/.X11-unix/X0}
# Connection stack (see nac_mock_w4_net_stack). Defaults are the guest's own
# paths; the overrides exist so the offline tests can exercise the markers.
NAC_MOCK_NET_CONNMAN=${NAC_MOCK_NET_CONNMAN:-1}
NAC_MOCK_NET_CONNMAN_WAIT=${NAC_MOCK_NET_CONNMAN_WAIT:-20}
NAC_MOCK_CONNMAN_BIN=${NAC_MOCK_CONNMAN_BIN:-/usr/sbin/connmand}
NAC_MOCK_CONNMAN_AUTH_BIN=${NAC_MOCK_CONNMAN_AUTH_BIN:-/usr/bin/ovip/Conn/ConnmanAuthAgent}
NAC_MOCK_CONNMAN_CONF=${NAC_MOCK_CONNMAN_CONF:-/etc/connman/main.conf}
NAC_MOCK_NAV_NET_WORKER=${NAC_MOCK_NAV_NET_WORKER:-1}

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

# Connection service for InternetApplication.
#
# The combined lane's services.d/40-nav-internet.sh has had this since W4 and
# it was never ported into the stock-overlay hook that the native systemd lane
# actually runs, so net.connman has no owner at all here: the stock unit file
# passes -c /etc/connman/main.conf, but this target has no connman unit and no
# connectivity provider (the W4 note records that InternetApplication does not
# initialise its HMI objects while the connection service is absent).
#
# Only the shipped binaries are started, exactly as the stock early-init does:
#   /usr/sbin/connmand                  -> net.connman
#   /usr/bin/ovip/Conn/ConnmanAuthAgent -> auth agent
# wifimgr is deliberately absent: it needs the CSR/unifi1 hardware, and the
# native lane stages no typed WiFi mock.
# The paths and bins are overridable for offline tests only; the defaults are
# the guest's own.
#
# Two hard rules, both learned from /tmp/nac-headed-best.log (2026-12-18):
#
#  1) Run once. The hook is sourced by nac-mock-net.service *and* by the
#     rt-start.sh service-hook loader, and both can land within 100 ms of each
#     other. Two `NAC_MOCK_NET_CONNMAN launch=connmand` lines (log 609/614)
#     mean two raw connmands fighting for net.connman, and the loser takes the
#     name away from the winner in a loop. A state marker makes the second
#     invocation a no-op.
#  2) Never compete with systemd. When the image does carry connman.service
#     (loaded, activating or active) that unit owns /usr/sbin/connmand and the
#     name; spawning a raw `/usr/sbin/connmand` next to it made connman.service
#     crash-loop (status=1/FAILURE x19 in the same log) because the second
#     process cannot own net.connman. The hook then only *waits* for the name.

# 1 when systemd knows a connman.service it is responsible for.
nac_mock_w4_connman_unit() {
    command -v systemctl >/dev/null 2>&1 || return 1
    _nac_cm_st=$(systemctl is-active connman.service 2>/dev/null || true)
    case "$_nac_cm_st" in
        active|activating|reloading|deactivating|failed) return 0 ;;
    esac
    # is-active says "inactive" for masked/absent units too; LoadState tells a
    # real unit (loaded) from an unknown/masked one. systemd 204's systemctl
    # has no --value option (it fails and returns nothing), so parse the
    # Property=Value line directly.
    _nac_cm_ld=$(systemctl show -p LoadState connman.service 2>/dev/null |
        sed -n 's/^LoadState=//p' | head -n 1)
    case "$_nac_cm_ld" in
        loaded|LoadState=loaded) return 0 ;;
    esac
    return 1
}

nac_mock_w4_net_stack() {
    [ "$NAC_MOCK_NET_CONNMAN" = 1 ] || { echo "NAC_MOCK_NET_CONNMAN=skipped"; return 0; }
    # 1) single-shot guard (see the comment block above)
    _nac_net_ran="$NAC_MOCK_W4_DIR/net-stack.ran"
    if [ -e "$_nac_net_ran" ]; then
        echo "NAC_MOCK_NET_CONNMAN=skipped reason=already_ran marker=$_nac_net_ran"
        return 0
    fi
    : >"$_nac_net_ran" 2>/dev/null || true
    # connmand opens /var/lib/connman and /var/run/connman and the stock unit
    # points main.conf at a /Data/mnt-wt symlink. /var and /Data are guest tmpfs
    # in this lane, so create the chain (NAC_MOCK_CONNMAN_ROOT is a test-only
    # prefix; it is empty in the guest).
    root=${NAC_MOCK_CONNMAN_ROOT:-}
    mkdir -p "$root/var/lib/connman" "$root/var/run/connman" \
             "$root/Data/mnt-wt/connman/defaultData" 2>/dev/null
    if [ ! -f "$root/Data/mnt-wt/connman/defaultData/main.conf" ]; then
        printf '[General]\n' >"$root/Data/mnt-wt/connman/defaultData/main.conf" 2>/dev/null
    fi
    if [ ! -f "$NAC_MOCK_CONNMAN_CONF" ]; then
        mkdir -p "$(dirname "$NAC_MOCK_CONNMAN_CONF")" 2>/dev/null
        printf '[General]\n' >"$NAC_MOCK_CONNMAN_CONF" 2>/dev/null
    fi
    if nac_mock_w4_connman_unit; then
        # systemd's own unit owns the binary and the bus name: do not fight it.
        echo "NAC_MOCK_NET_CONNMAN=systemd unit=connman.service launch=no"
    elif [ -x "$NAC_MOCK_CONNMAN_BIN" ] && ! pidof connmand >/dev/null 2>&1; then
        ( /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp \
            DBUS_SYSTEM_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
            DBUS_SESSION_BUS_ADDRESS="$DBUS_SESSION_BUS_ADDRESS" \
            "$NAC_MOCK_CONNMAN_BIN" -n -r \
              --nodevice=usb_eth0,eth0,eth1,eth_trace,unifi1,conti_pan,usb_atb2_cn \
              -c "$NAC_MOCK_CONNMAN_CONF" \
            >>"$NAC_MOCK_W4_DIR/connmand.log" 2>&1 & )
        echo "NAC_MOCK_NET_CONNMAN launch=connmand"
    fi
    n=0
    while [ "$n" -lt "$NAC_MOCK_NET_CONNMAN_WAIT" ]; do
        if nac_mock_w4_owned net.connman; then
            echo "NAC_MOCK_NET_CONNMAN=ready wait=${n}s"
            break
        fi
        n=$((n+1))
        sleep 1
    done
    nac_mock_w4_owned net.connman || echo "NAC_MOCK_NET_CONNMAN=fail"
    if [ -x "$NAC_MOCK_CONNMAN_AUTH_BIN" ] && ! pidof ConnmanAuthAgent >/dev/null 2>&1; then
        ( /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp \
            DBUS_SYSTEM_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
            DBUS_SESSION_BUS_ADDRESS="$DBUS_SESSION_BUS_ADDRESS" \
            "$NAC_MOCK_CONNMAN_AUTH_BIN" \
            >>"$NAC_MOCK_W4_DIR/connman-auth.log" 2>&1 & )
        echo "NAC_MOCK_NET_CONNMAN_AUTH launch=ConnmanAuthAgent"
    fi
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

nac_mock_w4_nav_start_enabled() {
    [ "${NAC_STOCK_NAV_START:-0}" = 1 ] || [ -e "$NAC_MOCK_W4_NAV_MARKER" ]
}

nac_mock_w4_nav_unit_loaded() {
    command -v systemctl >/dev/null 2>&1 || return 1
    _nac_nu_ld=$(systemctl show -p LoadState "$1" 2>/dev/null |
        sed -n 's/^LoadState=//p' | head -n 1)
    case "$_nac_nu_ld" in
        loaded|LoadState=loaded) return 0 ;;
    esac
    return 1
}

nac_mock_w4_stage_nav_data() {
    # Shipped positioning.xml writes under .../navengine/etc/positioning/, and
    # NavKitApp references ./home, ./persistent, ./content, ./sharedContent,
    # ./temporary (0x1f8e80). navkit/genkit/positioning-app run as stdOVIPuser.
    _nac_nav_run=${NAC_MOCK_NAV_RUN_DIR:-/run/navkit}
    mkdir -p "$NAC_MOCK_NAV_DATA/etc" \
             "$NAC_MOCK_NAV_DATA/home" \
             "$NAC_MOCK_NAV_DATA/content" \
             "$NAC_MOCK_NAV_DATA/sharedContent" \
             "$NAC_MOCK_NAV_DATA/temporary" \
             "$NAC_MOCK_NAV_DATA/persistent" \
             "$NAC_MOCK_NAV_DATA/positioning/settings" \
             "$NAC_MOCK_NAV_DATA/positioning/logs" \
             "$NAC_MOCK_NAV_DATA/etc/positioning/settings" \
             "$NAC_MOCK_NAV_DATA/etc/positioning/logs" \
             "$_nac_nav_run" 2>/dev/null
    chmod 0755 "$_nac_nav_run" 2>/dev/null || true
    if [ -d "${NAC_MOCK_NAV_ETC_SRC:-/etc/navkit}" ] && \
       [ ! -f "$NAC_MOCK_NAV_DATA/etc/deauville-genkit-config.xml" ]; then
        cp -a "${NAC_MOCK_NAV_ETC_SRC:-/etc/navkit}/." "$NAC_MOCK_NAV_DATA/etc/" 2>/dev/null
    fi
    # Stage shipped /usr/share/navkit/data/* RAM-only so NavKitApp finds
    # home/resources/translations.sqlite (CheckResources), SceneRenderer,
    # tmcserver, mapviewer2memoryconfig.xml and home/mctx.dat without writing
    # shipped firmware bytes. Symlink large read-only trees/files to save tmpfs
    # RAM; copy small mutable home/mctx.dat.
    _nac_nav_data_src=${NAC_MOCK_NAV_DATA_SRC:-/usr/share/navkit/data}
    _nac_st_res=missing
    _nac_st_sr=missing
    _nac_st_tmc=missing
    _nac_st_mv=missing
    _nac_st_mctx=missing
    if [ -d "$_nac_nav_data_src" ]; then
        if [ -e "$NAC_MOCK_NAV_DATA/home/resources" ] || [ -L "$NAC_MOCK_NAV_DATA/home/resources" ]; then
            _nac_st_res=present
        elif [ -d "$_nac_nav_data_src/home/resources" ] && \
             ln -s "$_nac_nav_data_src/home/resources" "$NAC_MOCK_NAV_DATA/home/resources" 2>/dev/null; then
            _nac_st_res=linked
        fi
        if [ -e "$NAC_MOCK_NAV_DATA/home/SceneRenderer" ] || [ -L "$NAC_MOCK_NAV_DATA/home/SceneRenderer" ]; then
            _nac_st_sr=present
        elif [ -d "$_nac_nav_data_src/home/SceneRenderer" ] && \
             ln -s "$_nac_nav_data_src/home/SceneRenderer" "$NAC_MOCK_NAV_DATA/home/SceneRenderer" 2>/dev/null; then
            _nac_st_sr=linked
        fi
        if [ -e "$NAC_MOCK_NAV_DATA/tmcserver" ] || [ -L "$NAC_MOCK_NAV_DATA/tmcserver" ]; then
            _nac_st_tmc=present
        elif [ -f "$_nac_nav_data_src/tmcserver" ] && \
             ln -s "$_nac_nav_data_src/tmcserver" "$NAC_MOCK_NAV_DATA/tmcserver" 2>/dev/null; then
            _nac_st_tmc=linked
        fi
        if [ -e "$NAC_MOCK_NAV_DATA/mapviewer2memoryconfig.xml" ] || [ -L "$NAC_MOCK_NAV_DATA/mapviewer2memoryconfig.xml" ]; then
            _nac_st_mv=present
        elif [ -f "$_nac_nav_data_src/mapviewer2memoryconfig.xml" ] && \
             ln -s "$_nac_nav_data_src/mapviewer2memoryconfig.xml" "$NAC_MOCK_NAV_DATA/mapviewer2memoryconfig.xml" 2>/dev/null; then
            _nac_st_mv=linked
        fi
        if [ -e "$NAC_MOCK_NAV_DATA/home/mctx.dat" ]; then
            _nac_st_mctx=present
        elif [ -f "$_nac_nav_data_src/home/mctx.dat" ] && \
             cp "$_nac_nav_data_src/home/mctx.dat" "$NAC_MOCK_NAV_DATA/home/mctx.dat" 2>/dev/null; then
            _nac_st_mctx=copied
        fi
    fi
    echo "NAC_MOCK_NAV_DATA_STAGE src=$_nac_nav_data_src resources=$_nac_st_res scenerenderer=$_nac_st_sr tmcserver=$_nac_st_tmc mapviewer=$_nac_st_mv mctx=$_nac_st_mctx"
    # Enable console="1" on RAM-only copies of logCfg.xml (never touches
    # shipped /etc/navkit/logCfg.xml) so NavKitMain and GenKit emit their
    # shipped loglevel=40 diagnostics to journald.
    if [ "${NAC_MOCK_NAV_LOG_CONSOLE:-1}" = "1" ]; then
        if [ -f "$NAC_MOCK_NAV_DATA/etc/logCfg.xml" ]; then
            sed 's/console="0"/console="1"/' "$NAC_MOCK_NAV_DATA/etc/logCfg.xml" \
                > "$NAC_MOCK_NAV_DATA/etc/logCfg.xml.tmp" 2>/dev/null && \
                mv "$NAC_MOCK_NAV_DATA/etc/logCfg.xml.tmp" "$NAC_MOCK_NAV_DATA/etc/logCfg.xml"
            rm -f "$NAC_MOCK_NAV_DATA/etc/logCfg.xml.tmp" 2>/dev/null || true
            echo "NAC_MOCK_NAV_LOGCFG target=etc console=1"
        fi
        if [ ! -f "$NAC_MOCK_NAV_DATA/home/logCfg.xml" ]; then
            cat > "$NAC_MOCK_NAV_DATA/home/logCfg.xml" <<'NAC_LOGCFG_EOF'
<?xml version="1.0" ?>
<log name="default" loglevel="40" enabled="1" override="1" uselinenumbers="1" timestamp="1" console="1" thirdparty="1" />
NAC_LOGCFG_EOF
            echo "NAC_MOCK_NAV_LOGCFG target=home console=1"
        fi
    fi
    # Stage an explicitly labelled placeholder factory data tree in NavKitApp's
    # WorkingDirectory (see notes/nav-emulator-fdt-2026-11-29.md). Never
    # overwrites an existing file and contains no real vehicle identity.
    _nac_fdt="$NAC_MOCK_NAV_DATA/emulator-fdt.txt"
    if [ ! -f "$_nac_fdt" ]; then
        cat > "$_nac_fdt" <<'NAC_FDT_EOF'
# emulator-fdt.txt — RAM-only laboratory placeholder fixture for NavKitApp.
# NOT observed vehicle data; firmware ships no device code.
# Key paths from NavKitApp CTextFactoryDataTree/CFDTDeviceInformation (0x1faca4-0x1fadcc).
/features/device-serial        PLACEHOLDER-SERIAL-000000
/features/media-id-0           PLACEHOLDER-MEDIA-ID-0
/features/ota-name             PLACEHOLDER-OTA-NAME
/options/gps/firmware-version  PLACEHOLDER-GPS-FW
/options/gps/type              PLACEHOLDER-GPS-TYPE
/options/screen/is-wide        true
/options/gprs/imei             PLACEHOLDER-IMEI
/options/gprs/iccid            PLACEHOLDER-ICCID
NAC_FDT_EOF
        echo "NAC_MOCK_NAV_FDT state=staged path=$_nac_fdt"
    else
        echo "NAC_MOCK_NAV_FDT state=present path=$_nac_fdt"
    fi
    if command -v id >/dev/null 2>&1 && id stdOVIPuser >/dev/null 2>&1; then
        chown -R stdOVIPuser:stdOVIP "$NAC_MOCK_NAV_DATA" "$_nac_nav_run" 2>/dev/null || true
    fi
    echo "NAC_MOCK_NAV_RUN dir=$_nac_nav_run"
    echo "NAC_MOCK_NAV_STAGE dir=$NAC_MOCK_NAV_DATA/etc"
    if [ -f "$NAC_MOCK_NAV_MAP/PSA.NKS" ] || [ -f "$NAC_MOCK_NAV_MAP/ROOT.NDS" ] || [ -f "$NAC_MOCK_NAV_MAP/DATA/ROOT.NDS" ]; then
        echo "NAC_MOCK_NAV_MAP=present dir=$NAC_MOCK_NAV_MAP"
    else
        echo "NAC_MOCK_NAV_MAP=missing path=$NAC_MOCK_NAV_MAP/PSA.NKS (stock nav map, not in the update)"
        mkdir -p "$NAC_MOCK_NAV_MAP/current" 2>/dev/null
    fi
}

nac_mock_w4_nav_status() {
    for _nac_ns_name in \
        org.genivi.navigationcore.MapMatchedPosition \
        com.tomtom.mapupdate.MapUpdate \
        org.genivi.positioning.EnhancedPosition \
        com.ovip.NavigationApplicationService.INavigation; do
        if nac_mock_w4_owned "$_nac_ns_name"; then
            echo "NAC_MOCK_NAV_BUS name=$_nac_ns_name owner=1"
        else
            echo "NAC_MOCK_NAV_BUS name=$_nac_ns_name owner=0"
        fi
    done
    if command -v pidof >/dev/null 2>&1; then
        echo "NAC_MOCK_NAV_PIDS navkit=$(pidof NavKitApp 2>/dev/null || echo 0) genkit=$(pidof GenKit 2>/dev/null || echo 0) positioning=$(pidof PositioningApp 2>/dev/null || echo 0) navapp=$(pidof NavigationApp 2>/dev/null || echo 0)"
    fi
}

nac_mock_w4_nav_stack() {
    # Navigation support stack (stock layout from the systemd units). Started
    # lazily on non---nav-map boots; when --nav-map / NAC_STOCK_NAV_START=1 is
    # active, prefer the shipped systemd units so User=stdOVIPuser, Type=notify
    # and Restrict/TCG drop-ins are respected instead of spawning duplicate root
    # processes alongside systemd.
    [ "$NAC_MOCK_NAV_STACK" = 1 ] || return 0
    nac_mock_w4_stage_nav_data
    if nac_mock_w4_nav_start_enabled && nac_mock_w4_nav_unit_loaded navkit.service; then
        for _nac_nu in positioning-app.service navkit.service genkit.service; do
            if systemctl --no-block start "$_nac_nu" 2>/dev/null; then
                echo "NAC_MOCK_NAV_STACK mode=systemd unit=$_nac_nu state=queued"
            else
                echo "NAC_MOCK_NAV_STACK mode=systemd unit=$_nac_nu state=start_failed"
            fi
        done
        nac_mock_w4_nav_status
        if nac_mock_w4_owned org.genivi.navigationcore.MapMatchedPosition; then
            echo "NAC_MOCK_NAV_STACK ready=MapMatchedPosition"
        else
            echo "NAC_MOCK_NAV_STACK pending=MapMatchedPosition"
        fi
        return 0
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
                    navstack) nac_mock_w4_nav_stack ;;
                    navstatus) nac_mock_w4_nav_status ;;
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

    # The connection stack needs only the system bus, so it goes first: the
    # stock HMI apps are started by nac-broker.service with no ordering against
    # this unit, and InternetApplication must not miss net.connman.
    echo "NAC_MOCK_NET_STACK=begin"
    nac_mock_w4_net_stack
    echo "NAC_MOCK_NET_STACK=end"

    # When --nav-map / NAC_STOCK_NAV_START=1 is active, stage navengine before
    # env/HMI waits so ConditionPathExists=/media/datastore_rw/nav/navengine
    # is already satisfied when systemd queues navkit/genkit/positioning-app.
    if [ "$NAC_MOCK_NAV_STACK" = 1 ] && nac_mock_w4_nav_start_enabled; then
        nac_mock_w4_stage_nav_data
    fi

    # Start the on-demand triggers first: a carousel click can arrive while the
    # HMI/first-swap wait below is still running.
    nac_mock_w4_trigger_loop &
    echo "NAC_MOCK_NET_TRIGGER=ready"

    # 1) wait for the display and the slirp network (hmi mode brings them up
    #    after the hooks; combined mode before them). See nac_mock_w4_env_wait.
    nac_mock_w4_env_wait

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
        if ! nac_mock_w4_nav_start_enabled; then
            nac_mock_w4_stage_nav_data
        else
            nac_mock_w4_nav_status
        fi
    else
        echo "NAC_MOCK_NAV_STACK=skipped"
    fi


    # Keep the worker (and its watch/trigger children) alive.
    wait
}

if [ "$NAC_MOCK_NAV_NET_WORKER" != 1 ]; then
    # Offline tests source this file and call the helpers directly.
    echo "NAC_MOCK_NET_WORKER=disabled"
    return 0
fi

( nac_mock_w4_worker ) 2>&1 | /bin/busybox tee "$NAC_MOCK_W4_LOG" &
echo "NAC_MOCK_NET_WORKER_PID=$!"
echo "NAC_MOCK_NAV_NET_LOG=$NAC_MOCK_W4_LOG"
return 0
