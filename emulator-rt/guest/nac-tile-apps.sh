#!/bin/sh
# nac-tile-apps.sh — on-demand real app launcher/show for the combined lane.
#
# Usage: nac-tile-apps.sh start|show|kill|stopall|list|diag [tile]
#   tile: media nav settings phone apps drive climate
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
# settings 5558, phone 5559, apps 5560, drive 5561, climate 5562. The host
# viewer binds one listener per stream before boot; an app started later
# connects to its port.
#
# Env knobs: NAC_TILE_MAX_APPS (default 2, LRU eviction), NAC_TILE_WAIT_SECS
# (default 240, wait for the app's bus name), NAC_TILE_APPS_LOG (default
# /tmp/nac-tile-apps.log for wrapper messages).
# Diagnostic knobs (off by default so witness behaviour is unchanged):
#   NAC_TILE_DBUS_TRACE=1  -> bridge logs every QDBusMessage::createMethodCall
#   NAC_TILE_QML_TRACE=1   -> QML_IMPORT_TRACE + qt.qml/qt.quick logging
#   NAC_TILE_QT_DEBUG=1    -> QT_DEBUG_PLUGINS=1
# `nac-tile-apps.sh diag [tile|all]` dumps /proc state + bus names while the
# app is alive; it only reads state (no window/bus mutation).

NAC_BUS=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}
# The extra.cmd channel runs in the initramfs shell, which does not inherit
# rt-start.sh's exports: point libdbus at the private system bus explicitly.
DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-$NAC_BUS}
DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-$NAC_BUS}
export DBUS_SYSTEM_BUS_ADDRESS DBUS_SESSION_BUS_ADDRESS
# Guest paths. The defaults are the real guest locations; the offline test
# (tests/test_tile_apps_luc_gate.py) points them at a sandbox. No runtime
# behaviour changes when they are unset.
NAC_DIR=${NAC_TILE_NAC_DIR:-/tmp/nac}
CALL_EXE=${NAC_TILE_CALL_EXE:-/bin/busybox}
work=${NAC_TILE_WORK:-/tmp/nac-tile-apps}
reg=$work/registry
mkdir -p "$work" 2>/dev/null
MAX_APPS=${NAC_TILE_MAX_APPS:-2}
WAIT_SECS=${NAC_TILE_WAIT_SECS:-240}
NB=com.ovip.interHMI.Communication
# Climate (AC) service contract. Static RE of the shipped adaptor
# (notes/re/climate-service-ownership-2026-12-06.md): the ONLY bus name
# registered by ClimateHMIServiceStub::createAdaptor is
# com.ovip.hmi.ClimateService. com.ovip.hmi.ClimateHMIService is the interface
# name (and the D-Bus activation alias), never an owned name. Waiting on or
# sending to the alias turns a healthy app into NAC_TILE_APP_TIMEOUT/no owner.
CLIMATE_SERVICE=${NAC_TILE_CLIMATE_SERVICE:-com.ovip.hmi.ClimateService}
CLIMATE_ALIAS=${NAC_TILE_CLIMATE_ALIAS:-com.ovip.hmi.ClimateHMIService}
CLIMATE_PATH=/OClimateHMIService

# Diagnostic knobs are exported by hmi-start.sh (boot env) because extra.cmd
# runs in the initramfs shell, which does not inherit rt-start.sh's environment.
# The file is RAM-only and absent in normal boots, so defaults stay untouched.
# Writer (hmi-start.sh) and reader share one helper, so the switch list and the
# persistence path cannot drift; nac_tile_diag_load exports every key for the
# child wrappers (nac-fake-unit.sh, nav stack), which are separate processes.
if [ -f "$NAC_DIR/nac-tile-diag-env.sh" ]; then
    . "$NAC_DIR/nac-tile-diag-env.sh"
    nac_tile_diag_load || true
else
    echo "NAC_TILE_DIAG_ENV_MISSING helper=$NAC_DIR/nac-tile-diag-env.sh"
fi
# apps 2026-11-28 (lead): do not rely on hmi-start.sh having created
# /tmp/nac/luc-show-enabled first - if the opt-in is in this shell's env,
# create the marker here so every LUC-context path below sees it. The marker
# is the only state shared with hmi-start.sh, and apps-k showed a run where no
# sltMainScreenActive was sent at all, so the creation is logged explicitly.
if [ "${NAC_RT_TILE_LUC_SET_APP:-0}" = 1 ]; then
    mkdir -p "$NAC_DIR" 2>/dev/null
    if : > "$NAC_DIR/luc-show-enabled" 2>/dev/null; then
        echo "NAC_TILE_LUC_SET_APP_MARKER created=1 path=$NAC_DIR/luc-show-enabled"
    else
        echo "NAC_TILE_LUC_SET_APP_MARKER created=0 path=$NAC_DIR/luc-show-enabled"
    fi
fi

# tile port binary
#
# Slot discipline (owner directive 2026-11-29, up to three QEMUs at once):
# every app stream is offset from a base port, slot 1 keeping the historic
# 5555/5556.. and slot 2/3 adding 100/200 (5655/5755). NAC_TILE_PORT_BASE is
# exported by rt-start.sh for every tile it launches (the guest shell's own
# invocation after a host press does not inherit that env, so the host passes
# it inline on the mailbox line whenever the slot is not 1).
_tile_base=${NAC_TILE_PORT_BASE:-5555}
_shift() { echo $(( _tile_base + $1 )); }
PORTS="media $(_shift 1) /usr/bin/ovip/Media/MediaApp
nav $(_shift 2) /usr/bin/ovip/Nav/NavigationApp
settings $(_shift 3) /usr/bin/ovip/Settings/SettingsApp
phone $(_shift 4) /usr/bin/ovip/Conn/PhoneApplication
apps $(_shift 5) /usr/bin/ovip/Conn/InternetApplication
drive $(_shift 6) /usr/bin/ovip/Vehicle/DriveApplication/DriveApplication
climate ${NAC_TILE_CLIMATE_PORT:-$(_shift 7)} /usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication"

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
    name=${1##*/}
    p=$(/bin/busybox pidof "$name" 2>/dev/null)
    if [ -n "$p" ]; then echo "${p%% *}"; return; fi
    # Linux comm is 15 chars; pidof can miss longer names. Match /proc/*/comm
    # only, never a ps line: the launcher's own command line contains the app
    # path and used to be mistaken for a live app.
    short=$(printf %s "$name" | /bin/busybox cut -c1-15)
    for d in /proc/[0-9]*; do
        [ -r "$d/comm" ] || continue
        c=$(/bin/busybox cat "$d/comm" 2>/dev/null)
        if [ "$c" = "$short" ] || [ "$c" = "$name" ]; then
            echo "${d#/proc/}"
            return
        fi
    done
    echo
}

# app_pid() misses a process whose comm does not match the binary name, so the
# ownership wait cannot tell "died before exec" from "running, silent". These
# two answer that from /proc, read-only:
#   exec_cmdline <pid>  -> command line with NULs as spaces (empty if gone)
#   app_live    <path>  -> every pid whose cmdline names that binary
exec_cmdline() {
    [ -r "/proc/$1/cmdline" ] || return 0
    /bin/busybox tr '\000' ' ' <"/proc/$1/cmdline" 2>/dev/null | \
        /bin/busybox sed -e 's/ *$//'
}

app_live() {
    name=${1##*/}
    for d in /proc/[0-9]*; do
        [ -r "$d/cmdline" ] || continue
        cl=$(/bin/busybox tr '\000' ' ' <"$d/cmdline" 2>/dev/null)
        case " $cl " in
            *" $name "*|*"/$name "*) echo "${d#/proc/}" ;;
        esac
    done
}

wait_owner() {   # bus seconds [binary]
    i=0
    while [ "$i" -lt "$2" ]; do
        dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null \
            | grep -q 'boolean true' && return 0
        # A binary that already exited cannot ever own the name; fail fast so
        # the caller can report the app log instead of waiting the full timeout.
        # The 3 s default assumes the app binary is visible in ps within 3 s;
        # under a very slow single-vCPU TCG host the exec alone takes minutes,
        # so the fast-fail delay is a knob (NAC_TILE_FAIL_FAST_SECS) for slow
        # lanes.
        if [ "$i" -ge "${NAC_TILE_FAIL_FAST_SECS:-3}" ] && [ -n "$3" ] \
                && [ -z "$(app_pid "$3")" ]; then
            return 2
        fi
        # Post-exec liveness guard (climate run1, 2026-12-01): app_pid() cannot
        # see an app between this script's `exec` and the moment it renames its
        # comm (the ClimateApplication binary was alive and sampling sensors in
        # run1 while pidof/comm both missed it). A live launcher pid proves the
        # exec happened, but only a /proc scan that FINDS a process for the
        # current binary is proof that it runs: silence alone is never taken as
        # liveness.
        if [ "$i" -ge "${NAC_TILE_FAIL_FAST_SECS:-3}" ] && [ -n "${4:-}" ] &&
           [ "$(exec_cmdline "$4")" = "$3" ]; then
            live=$(app_live "$3")
            if [ -n "$live" ]; then
                echo "NAC_TILE_APP_EXEC_ALIVE bin=$3 launch_pid=$4 pid=$live"
                return 3
            fi
        fi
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

call_app() {   # dest object_path interface.method [args...]
    d=$1 p=$2 m=$3; shift 3
    dbus-send --system --type=method_call --dest="$d" "$p" "$m" "$@" 2>/dev/null
}

show_domain() {   # tile dest object_path interface.method [args...]
    t=$1 d=$2 p=$3 m=$4; shift 4
    i=0
    while [ "$i" -lt 10 ]; do
        call_app "$d" "$p" "$m" "$@" && break
        i=$((i+1)); sleep 1
    done
    echo "NAC_TILE_APP_SHOW tile=$t via=domain dest=$d path=$p method=$m"
    # The climate witness keys on this marker to distinguish the app's own
    # screen from the master's mirror, but the launcher stdout is redirected to
    # a RAM file. Mirror the decisive markers to the console.
    [ "$t" = climate ] && \
        cconsole "NAC_TILE_APP_SHOW tile=$t via=domain dest=$d path=$p method=$m"
    return 0
}

name_owned() {   # bus-name -> status 0 iff the name has an owner
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null |
        grep -q 'boolean true'
}

tile_unit() {   # tile -> LUC unit string (empty when the tile has none)
    case "$1" in
        apps) echo ovip-sys-conn-internet-app.service ;;
        nav)  echo navapp.service ;;
        climate) echo ovip-sys-veh-climate.service ;;
        *)    echo "" ;;
    esac
}

tile_app_bus() {   # tile -> the app's own well-known bus name
    case "$1" in
        apps)  echo com.ovip.hmi.internet.InternetDataService ;;
        drive) echo com.ovip.hmi.DriveService ;;
        *)    echo "" ;;
    esac
}

luc_set_app_enabled() {
    [ "${NAC_RT_TILE_LUC_SET_APP:-0}" = 1 ] && return 0
    [ -e "$NAC_DIR/luc-show-enabled" ] && return 0
    return 1
}

slt_msa() {   # tile unit tag - stock sltMainScreenActive, logs the D-Bus return
    # Sets SLT_MSA_REPLY=ok|error|sent|none for the caller (luc_context_arm
    # counts real `REPLY ok` answers; a blind send is not success).
    SLT_MSA_REPLY=none
    msa_spec="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltMainScreenActive|V:s:HMIInternalApplication|s:$2"
    msa_out=$(DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" NAC_DBUS_CALL="$msa_spec" \
        NAC_DBUS_CALL_WAIT_MS=${NAC_DBUS_CALL_WAIT_MS:-3000} \
        LD_PRELOAD="$NAC_DIR/libNacDbusCall.so" "$CALL_EXE" true 2>&1)
    if echo "$msa_out" | grep -q 'REPLY ok'; then
        SLT_MSA_REPLY=ok
        echo "NAC_TILE_SLT_MSA tile=$1 unit=$2 tag=$3 reply=ok"
    elif echo "$msa_out" | grep -q 'REPLY error='; then
        SLT_MSA_REPLY=error
        echo "NAC_TILE_SLT_MSA tile=$1 unit=$2 tag=$3 $(echo "$msa_out" | grep -o 'REPLY error=[^ ]*' | head -n 1)"
    elif echo "$msa_out" | grep -q '^SENT '; then
        SLT_MSA_REPLY=sent
        echo "NAC_TILE_SLT_MSA tile=$1 unit=$2 tag=$3 reply=sent-no-wait"
    else
        echo "NAC_TILE_SLT_MSA tile=$1 unit=$2 tag=$3 reply=no-output"
    fi
}

luc_context_arm() {   # tile unit -> 0 iff the broker answered `REPLY ok`
    # Pre-launch stock LUC-context call, deterministic against the two observed
    # failure modes (apps-j: 1 landed call, no stream; apps-k: 0 calls):
    #   1. wait (bounded) until the real master owns org.ovip.uifwk, so a send
    #      cannot return ServiceUnknown into the void;
    #   2. send exactly the stock ClientBroker sltMainScreenActive(unit) with a
    #      reply wait, NAC_TILE_PRE_RETRIES times (default 10, 1 s apart) and
    #      count the real `REPLY ok` answers. All sends happen; do not stop at
    #      the first ok - setMainScreenActive only assigns mRequestedAppId when
    #      CKey::save succeeds, and that save is intermittent
    #      (notes/RE-LUC-CHAIN-2026-11-26.md).
    # Returns 0 when at least one call landed (armed), 1 on the bounded failure
    # path (caller logs UNCONFIRMED and still launches; the post-launch re-arm
    # then retries once the app owns its bus name).
    lca_t=$1 lca_unit=$2
    pw=0
    pwlimit=${NAC_TILE_PRE_WAIT_SECS:-30}
    while [ "$pw" -lt "$pwlimit" ]; do
        name_owned org.ovip.uifwk && break
        pw=$((pw + 1))
        sleep 1
    done
    pw_owned=$(name_owned org.ovip.uifwk && echo 1 || echo 0)
    echo "NAC_TILE_PRE_MASTER_WAIT tile=$lca_t wait=${pw}s limit=${pwlimit}s owned=$pw_owned"
    [ "$lca_t" = climate ] && cconsole \
        "NAC_TILE_PRE_MASTER_WAIT tile=$lca_t wait=${pw}s owned=$pw_owned"
    # apps-m11: notifyAlive reached the master but startLUCApp never ran, i.e.
    # the requested app id was not set. A `reply=ok` only means the broker
    # dispatched the call; setMainScreenActive assigns mRequestedAppId only
    # when CPersistence::CKey::save(HmiSessionState) returns TRUE, and that is
    # visible in the DLT. So the pre-launch gate now retries the stock call
    # until a NEW save=TRUE line appears (bounded), and only then launches.
    dlt=${NAC_TILE_DLT_LOG:-/tmp/nac-dlt-receive.log}
    # The master writes the requested app id as the UNIT string (apps-m12 DLT:
    # CKey::save(QString: ovip-sys-conn-internet-app.service ): TRUE per call).
    # HmiSessionState is the session key, written once at boot - counting it
    # made the gate a false negative.
    save_pat="CKey::save(QString: $lca_unit ): TRUE"
    pr=0
    prmax=${NAC_TILE_PRELAND_ATTEMPTS:-${NAC_TILE_PRE_RETRIES:-20}}
    okn=0
    saved=0
    if [ ! -f "$dlt" ]; then
        echo "NAC_TILE_PRELAND_SAVE no_dlt path=$dlt fallback=reply_ok"
    fi
    pland_secs=${NAC_TILE_PRELAND_SECS:-60}
    pland_end=$(( $(date +%s 2>/dev/null || echo 0) + pland_secs ))
    while [ "$pr" -lt "$prmax" ]; do
        if [ "$pland_end" != 0 ] && [ "$(date +%s 2>/dev/null || echo 0)" -ge "$pland_end" ]; then
            echo "NAC_TILE_PRELAND_DEADLINE secs=$pland_secs attempts=$pr"
            [ "$lca_t" = climate ] && cconsole \
                "NAC_TILE_PRELAND_DEADLINE tile=$lca_t secs=$pland_secs attempts=$pr ok=$okn"
            break
        fi
        pr=$((pr + 1))
        before=0
        [ -f "$dlt" ] && before=$(grep -ac "$save_pat" "$dlt" 2>/dev/null)
        before=${before:-0}
        slt_msa "$lca_t" "$lca_unit" "pre$pr"
        [ "$SLT_MSA_REPLY" = ok ] && okn=$((okn + 1))
        sleep 1
        after=$before
        [ -f "$dlt" ] && after=$(grep -ac "$save_pat" "$dlt" 2>/dev/null)
        after=${after:-0}
        echo "NAC_TILE_PRELAND_SAVE attempt=$pr before=$before after=$after"
        if [ -f "$dlt" ] && [ "${after:-0}" -gt "${before:-0}" ]; then
            saved=1
            break
        fi
    done
    echo "NAC_TILE_LUC_SET_APP tile=$lca_t unit=$lca_unit attempts=$pr ok=$okn saved=$saved"
    if [ -f "$dlt" ]; then
        if [ "$saved" = 1 ]; then
            return 0
        fi
        echo "NAC_TILE_PRELAND_SAVE_UNCONFIRMED tile=$lca_t unit=$lca_unit attempts=$pr reason=no_save_true"
        return 1
    fi
    if [ "$okn" -gt 0 ]; then
        return 0
    fi
    echo "NAC_TILE_LUC_SET_APP_UNCONFIRMED tile=$lca_t unit=$lca_unit attempts=$pr ok=0 reason=no_reply_ok"
    return 1
}

# Nav/Internet have no shipped D-Bus show method; the stock path is the
# master's ScreenManager requestShow after the app has registered its screen.
# Until a shm-id helper exists, report the honest state instead of a fake show.
# Guest-initiated diagnostics. The serial console is a poor command channel
# (the shell stops consuming extra.cmd once the app starts), but the guest can
# always *write* to it. Everything a climate miss needs is therefore printed
# here by the launcher itself, bounded and line-oriented.
#
# The witness starts this launcher with stdout redirected to a RAM file, so a
# plain echo in the report never reaches the host (run7 2026-11-29: the console
# only carried CLIMATE_START_BG). Every report line is therefore written to
# stdout AND to /dev/console; reading it needs no host command and no probe.
cprint() {
    echo "$*"
    echo "$*" >>/dev/console 2>/dev/null
}

# One console-only copy of a decisive launcher marker, so the RAM-log
# redirection cannot hide launch/show/ownership state from the host witness.
cconsole() {
    echo "$*" >>/dev/console 2>/dev/null
}

climate_report() {
    cprint "NAC_TILE_CLIMATE_REPORT begin"
    # The contract first: which name is expected, which one is only the
    # interface/activation alias, and what the real bus says about each.
    # NameHasOwner is answered by the real bus, never by us.
    cprint "NAC_TILE_CLIMATE_BUS expected=$CLIMATE_SERVICE" \
        "alias=$CLIMATE_ALIAS path=$CLIMATE_PATH" \
        "iface=$CLIMATE_ALIAS"
    if name_owned "$CLIMATE_SERVICE"; then
        cprint "NAC_TILE_CLIMATE_OWNER name=$CLIMATE_SERVICE owned=1"
        pidline=$(dbus-send --system --print-reply --reply-timeout=2000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.GetConnectionUnixProcessID \
            "string:$CLIMATE_SERVICE" 2>/dev/null |
            /bin/busybox grep -a 'uint32' | /bin/busybox tail -1)
        cprint "NAC_TILE_CLIMATE_OWNER_PID name=$CLIMATE_SERVICE $pidline"
    else
        cprint "NAC_TILE_CLIMATE_OWNER name=$CLIMATE_SERVICE owned=0"
    fi
    if name_owned "$CLIMATE_ALIAS"; then
        cprint "NAC_TILE_CLIMATE_OWNER name=$CLIMATE_ALIAS owned=1"
    else
        cprint "NAC_TILE_CLIMATE_OWNER name=$CLIMATE_ALIAS owned=0"
    fi
    cprint "--- introspect"
    if name_owned "$CLIMATE_SERVICE"; then
        dbus-send --system --print-reply --reply-timeout=2000 \
            --dest="$CLIMATE_SERVICE" "$CLIMATE_PATH" \
            org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null |
            /bin/busybox head -8 |
            while IFS= read -r l; do cprint "$l"; done
    else
        cprint "skipped=no_owner name=$CLIMATE_SERVICE"
    fi
    cprint "--- watch"
    /bin/busybox tail -6 /tmp/nac-tile-app-watch.log 2>/dev/null |
        while IFS= read -r l; do cprint "$l"; done
    cprint "--- exit"
    /bin/busybox tail -3 /tmp/nac-tile-exit.log 2>/dev/null |
        while IFS= read -r l; do cprint "$l"; done
    cprint "--- applog"
    /bin/busybox tail -30 "$work/climate.log" 2>/dev/null |
        while IFS= read -r l; do cprint "$l"; done
    cprint "--- clhm"
    # The app's own lines name the failing ownership step. G3/G3a-c are the QSF
    # lookup; G6 is registerService. Absence of all of them means
    # CClimateHMIMain was never constructed (G0 class).
    # The bound is 60 lines, not 20: the ownership steps print early in the app
    # log but the "Received signal" lines that follow can be many, and a tail
    # that drops "Interface found" would hide the G3/G6 split.
    /bin/busybox grep -aE 'Interface found|accessGranted|invoking method createAdaptor|m_pClimateAdaptorPlugin is NULL|m_ServiceDbusServer is null|m_pServiceImpl is NULL|Service was registered over systemBus|DBus service config OK' \
        "$work/climate.log" 2>/dev/null |
        /bin/busybox tail -60 |
        while IFS= read -r l; do cprint "$l"; done
    cprint "--- stream"
    /bin/busybox grep -a STREAM_CONNECTED "$work/climate.log" 2>/dev/null |
        /bin/busybox tail -3 |
        while IFS= read -r l; do cprint "$l"; done
    cprint "--- dlt"
    # Both spellings the shipped app uses (ClimateFunctionLogic and
    # TemperatureFunctionLogic): with NAC_MOCK_VEHICLE_TAGIDS=1 the value is the
    # id's position in the registration call, which is what binds name -> id.
    /bin/busybox grep -aE "Received signal|Received SIG_ID_" \
        /tmp/nac-dlt-receive.log 2>/dev/null |
        /bin/busybox tail -24 |
        while IFS= read -r l; do cprint "$l"; done
    cprint "--- applogrcv"
    # Same lines from the app's own log, in case DLT did not carry them
    # (NAC_RT_DLT_OK may fail: the live TCP client and the offline trace are
    # both best-effort). Bounded, so a chatty app cannot flood the console.
    /bin/busybox grep -aE "Received signal|Received SIG_ID_" \
        "$work/climate.log" 2>/dev/null |
        /bin/busybox tail -24 |
        while IFS= read -r l; do cprint "$l"; done
    cprint "--- dltpresence"
    /bin/busybox grep -ai presence /tmp/nac-dlt-receive.log 2>/dev/null |
        /bin/busybox tail -6 |
        while IFS= read -r l; do cprint "$l"; done
    cprint "--- names"
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null |
        /bin/busybox grep -aE "Climate|airq|thermal" |
        while IFS= read -r l; do cprint "$l"; done
    cprint "NAC_TILE_CLIMATE_REPORT end"
}

show_master_or_reclick() {   # tile
    echo "NAC_TILE_APP_RECLICK_REQUIRED tile=$1 reason=no_shm_helper"
    # The app registers its ClientBroker client and AEC application on its own,
    # but the stock master only starts the LUC app after LUC is enabled. The
    # HMI normally calls sltLUCEnable(); in this lane no user-switch/LUC context
    # arrives, so try the same stock master method before giving up. No pixels
    # are drawn here; this only drives the real broker.
    [ "${NAC_TILE_MASTER_LUC:-1}" = 1 ] || return 0
    luc_unit=$(tile_unit "$1")
    app_bus=$(tile_app_bus "$1")
    # Wait for the real master bus name first (bounded). apps-k (2026-11-28):
    # the master process existed from t=20s but never owned org.ovip.uifwk on a
    # starved boot, so every broker call returned ServiceUnknown and the app
    # sat in poll_schedule_timeout with no frame. The old fixed 60s limit was
    # not enough on a slow boot either.
    mw=0
    mlimit=${NAC_TILE_MASTER_WAIT_SECS:-120}
    while [ "$mw" -lt "$mlimit" ]; do
        name_owned org.ovip.uifwk && break
        mw=$((mw + 1))
        sleep 1
    done
    echo "NAC_TILE_MASTER_WAIT tile=$1 wait=${mw}s limit=${mlimit}s owned=$(name_owned org.ovip.uifwk && echo 1 || echo 0)"
    # Bounded wait KEYED ON THE APP'S OWN STATE, not a fixed sleep: the app's
    # well-known bus name (or its sltAlive/sltApplicationIdAvailable trace in
    # its log) proves the shipped registration finished.
    rw=0
    rlimit=${NAC_TILE_REG_WAIT_SECS:-60}
    reg_ok=0
    reg_via=none
    while [ "$rw" -lt "$rlimit" ]; do
        if [ -n "$app_bus" ] && name_owned "$app_bus"; then
            reg_ok=1
            reg_via=bus
            echo "NAC_TILE_APP_REGISTERED tile=$1 after=${rw}s own=${reg_ok} via=bus"
            break
        fi
        if grep -aqE 'method=sltAlive|method=sltApplicationIdAvailable' \
                "$work/$1.log" 2>/dev/null; then
            # Broker-session proof only: the app talked to the master, but its
            # own well-known bus name is NOT owned yet. W88: the old marker
            # printed own=1 for this case too, which read as service ownership
            # (evidence/internet-app-dbus-2026-12-10-slot4 console showed
            # own=1 while the ownership question was still open). Keep the
            # proof, label which one it is.
            reg_ok=1
            reg_via=log
            echo "NAC_TILE_APP_REGISTERED tile=$1 after=${rw}s own=${reg_ok} via=log"
            break
        fi
        rw=$((rw + 2))
        sleep 2
    done
    if [ "$rw" -ge "$rlimit" ]; then
        echo "NAC_TILE_APP_REGISTERED tile=$1 timeout=${rlimit}s own=${reg_ok} via=${reg_via}"
    fi
    # Explicit, unambiguous service-ownership readout (W88): a fresh
    # NameHasOwner on the tile's app bus at this moment, independent of the
    # loop above, so a witness can record real ownership (owned=1) separately
    # from broker-session proof (via=log).
    if [ -n "$app_bus" ]; then
        if name_owned "$app_bus"; then bus_owned=1; else bus_owned=0; fi
        echo "NAC_TILE_APP_BUS_OWNED tile=$1 bus=$app_bus owned=$bus_owned"
    fi
    # Re-arm the STOCK LUC context, bounded, until the app performs its own
    # first swap. apps-i/j/k (2026-11-28, lead's counts): the pass had
    # sltMainScreenActive=2 with sltLUCRequested=0 - the gate is the context
    # call LANDING while the master owns the name and the app is alive, not a
    # LUC request. Each attempt drives the same stock interfaces the shipped
    # master answers: sltLUCEnable -> sltMainScreenActive(V:s:HMIInternalApplication
    # s:<unit>) -> (apps) the stock NSC LUC registration sequence. Every call's
    # D-Bus return is logged via NAC_TILE_SLT_MSA / MASTER_LUC_ENABLE. The app
    # must still show itself (its own NAC_RT_GLDIAG swap#, a real swap); no
    # show is faked and no verdict rule changes.
    # 2026-12-12 slot 8 (evidence/nav-mapupdate-2026-12-12-slot8): matching
    # NAC_RT_STREAM_CONNECTED here fired at after=0s for EVERY app, because
    # the bridge prints it at egl init - before any swap. NavigationApp (the
    # one tile that never swapped) was therefore declared NAC_TILE_APP_SHOWN
    # immediately and this rearm loop stopped after attempt 1. Shown now means
    # the app's own first swap marker only; six_tile_witness.py keeps the same
    # distinction (rec['connected'] vs rec['gl_swap']).
    n=0
    nmax=${NAC_TILE_LUC_REARM_MAX:-3}
    while [ "$n" -lt "$nmax" ]; do
        n=$((n + 1))
        dbus-send --system --type=method_call --print-reply --reply-timeout=3000 \
            --dest=org.ovip.uifwk /Public/Broker \
            org.ovip.uifwk.clientbroker.sltLUCEnable 2>&1 | head -n 2 |
            while IFS= read -r l; do echo "NAC_TILE_MASTER_LUC_ENABLE reply=$l"; done
        echo "NAC_TILE_LUC_REARM tile=$1 attempt=$n unit=$luc_unit registered=$reg_ok"
        if [ -n "$luc_unit" ] && luc_set_app_enabled; then
            slt_msa "$1" "$luc_unit" "rearm$n"
            echo "NAC_TILE_LUC_SET_APP tile=$1 unit=$luc_unit attempt=$n reply=$SLT_MSA_REPLY"
        fi
        if [ "$1" = apps ] && luc_set_app_enabled &&
           [ -x "$NAC_DIR/libNacLucSeed.so" ] &&
           [ -f "$NAC_DIR/services.d/96-luc-seed.sh" ]; then
            NAC_RT_SEED_LUC=1 \
            NAC_RT_SEED_LUC_UNIT=luc@ovip-sys-conn-internet-app.service \
                sh "$NAC_DIR/services.d/96-luc-seed.sh" \
                >"${NAC_TILE_LUC_RESEED_LOG:-/tmp/nac-luc-reseed.log}" 2>&1
            echo "NAC_TILE_LUC_RESEED tile=$1 unit=luc@ovip-sys-conn-internet-app.service attempt=$n"
        fi
        sw=0
        swait=${NAC_TILE_SHOW_WAIT_SECS:-20}
        while [ "$sw" -lt "$swait" ]; do
            # A real first swap only: NAC_RT_STREAM_CONNECTED is an egl-init
            # marker every app emits before any swap (see the comment above).
            if grep -aq 'NAC_RT_GLDIAG swap#' "$work/$1.log" 2>/dev/null; then
                echo "NAC_TILE_APP_SHOWN tile=$1 attempt=$n after=${sw}s"
                return 0
            fi
            sw=$((sw + 2))
            sleep 2
        done
        echo "NAC_TILE_LUC_REARM_WAIT tile=$1 attempt=$n shown=0 wait=${sw}s"
    done
    echo "NAC_TILE_LUC_REARM_EXHAUSTED tile=$1 attempts=$nmax"
}

start_nav_stack() {
    [ "${NAC_TILE_NAV_STACK:-1}" = 1 ] || return 0
    # Guest paths/commands. Defaults are the real guest locations; the offline
    # test (tests/test_nav_open_spy_wiring.py) points them at a sandbox. No
    # runtime behaviour changes when any of them is unset.
    navkit_bin=${NAC_TILE_NAVKIT_BIN:-/usr/bin/NavKitApp}
    genkit_bin=${NAC_TILE_GENKIT_BIN:-/usr/bin/GenKit}
    nav_spy_so=${NAC_TILE_NAV_SPY_SO:-$NAC_DIR/libNacNavOpenSpy.so}
    nav_engine_dir=${NAC_TILE_NAV_ENGINE_DIR:-/media/datastore_rw/nav/navengine}
    nav_etc_dir=${NAC_TILE_NAV_ETC_DIR:-/media/datastore_rw/nav/navengine/etc}
    nav_map_dir=${NAC_TILE_NAV_MAP_DIR:-/media/nav/map}
    navkit_etc_src=${NAC_TILE_NAVKIT_ETC:-/etc/navkit}
    nav_bb=${NAC_TILE_BUSYBOX:-/bin/busybox}
    nav_fake_unit=${NAC_TILE_FAKE_UNIT_HELPER:-/tmp/nac/nac-fake-unit.sh}
    [ -x "$navkit_bin" ] || return 0
    # LD_PRELOAD for the STAT_SPY must be expanded HERE (this shell has the
    # exported switches); inside `env -i ... "LD_PRELOAD=${LD_PRELOAD:-}"` it
    # would expand in this shell anyway, but going through spy-exec first made
    # it empty in the child. Pass it as a ready-made env word instead.
    nac_ld=
    if [ "${NAC_RT_STAT_SPY:-0}" = "1" ] && [ -e "$NAC_DIR/libNacStatSpy.so" ]; then
        nac_ld="LD_PRELOAD=$NAC_DIR/libNacStatSpy.so:$NAC_DIR/libNacPclSpy.so"
    fi
    # Opt-in nav open/openat spy (B5 / NDS dataset question).  Observes and
    # forwards only; the launcher behaviour is unchanged when the switch is off.
    # Markers: NAV_SPY_* in navkit.log + the spy log /tmp/nav-open-spy.log
    # (printed by nac-evidence.sh nav). NAC_RT_NAV_OPEN_SPY and
    # NAC_RT_NAV_SPY_REGISTRY arrive through the shared diag-env helper above.
    nac_spy_env=
    if [ "${NAC_RT_NAV_OPEN_SPY:-0}" = "1" ] && [ -e "$nav_spy_so" ]; then
        if [ -n "$nac_ld" ]; then
            nac_ld="$nac_ld:$nav_spy_so"
        else
            nac_ld="LD_PRELOAD=$nav_spy_so"
        fi
        nac_spy_env="NAC_NAV_OPEN_SPY=1 NAC_NAV_SPY_LOG=/tmp/nav-open-spy.log"
        [ "${NAC_RT_NAV_SPY_REGISTRY:-1}" = "1" ] &&
            nac_spy_env="$nac_spy_env NAC_NAV_SPY_REGISTRY=1"
        echo "NAC_TILE_NAV_SPY preload=$nav_spy_so registry=${NAC_RT_NAV_SPY_REGISTRY:-1}"
    elif [ "${NAC_RT_NAV_OPEN_SPY:-0}" = "1" ]; then
        # The switch reached the launcher but the runtime did not pack the
        # preload. Say it out loud: launching without the observation must not
        # look like a clean "switch off" run.
        echo "NAC_TILE_NAV_SPY_MISSING switch=1 path=$nav_spy_so"
    fi
    # TH-NH-1 (2026-12-06, merged REA verdict
    # notes/re/nds-rc139-profile-dependency-2026-12-06.md): the previous
    # test-double assumed the link VAs were the runtime VAs and never bound.
    # This opt-in preload resolves the live libNavKit.NDS.so load bias in
    # /proc/self/maps, validates the shipped holder getter/setter opcodes, and
    # binds a labelled fixture through the live holder. Diagnostic only; the
    # launch word list is unchanged when the switch is off.
    nac_holder_env=
    if [ "${NAC_RT_NAV_HOLDER_BIND:-0}" = "1" ]; then
        if [ -e "$NAC_DIR/libNacNavHolderBind.so" ]; then
            if [ -n "$nac_ld" ]; then
                nac_ld="$nac_ld:$NAC_DIR/libNacNavHolderBind.so"
            else
                nac_ld="LD_PRELOAD=$NAC_DIR/libNacNavHolderBind.so"
            fi
            nac_holder_env="NAC_NAV_HOLDER_BIND=1 NAC_NAV_HOLDER_LOG=/tmp/nav-holder.log"
            # opt-in trace of the gate (0x3823a144) / key function
            # (0x3824fd04): a first-word redirection restored on unload, so
            # the run's evidence must say so (see the nav-holder plan note).
            case "${NAC_RT_NAV_HOLDER_TRACE:-0}" in
                fdwatch) nac_holder_env="$nac_holder_env NAC_RT_NAV_HOLDER_TRACE=fdwatch" ;;
                pers|fd04|both)
                    nac_holder_env="$nac_holder_env NAC_RT_NAV_HOLDER_TRACE=${NAC_RT_NAV_HOLDER_TRACE}" ;;
            esac
            echo "NAC_TILE_NAV_HOLDER_BIND preload=$NAC_DIR/libNacNavHolderBind.so mode=bind trace=${NAC_RT_NAV_HOLDER_TRACE:-0}"
        else
            # On-but-not-packed must not look like a clean "switch off" run.
            echo "NAC_TILE_NAV_HOLDER_BIND_MISSING switch=1 path=$NAC_DIR/libNacNavHolderBind.so"
        fi
    fi
    # nav run5 (notes/re/nav-prebus-death-2026-12-07.md §2.4/§8.1): the stock
    # navkit.service sets NAVKIT_REFLECTION_PORT=uds:///run/navkit;3000 (the
    # VFS path PLUS a 3000 suffix).  The lane used the bare path, which is a
    # difference from the unit nobody has ever tested.  Opt-in switch restores
    # the unit's exact value; off keeps run4's word list untouched.
    nav_reflection=${NAC_RT_NAV_REFLECTION_PORT:-uds:///run/navkit}
    if [ "${NAC_RT_NAV_REFLECTION_SUFFIX:-0}" = 1 ]; then
        nav_reflection='uds:///run/navkit;3000'
    fi
    /bin/mkdir -p "$nav_etc_dir" "$nav_map_dir" 2>/dev/null
    /bin/cp -a "$navkit_etc_src"/. "$nav_etc_dir"/ 2>/dev/null
    # Crash reporter for NavKitApp -- the app rc=139 that keeps nav no-claim.
    # NavKitApp is launched HERE (not through start_one), so the on-demand
    # lane's NAC_RT_CRASH_PRELOAD handling below never reached it: nav-holder-
    # run2 died 139 with no NAC_RT_CRASH line at all, which is why "name the
    # crash PC" was still open.  Opt-in, first in LD_PRELOAD so it installs
    # before the shipped libraries; it chains, prints
    # `NAC_RT_CRASH sig=.. comm=.. pid=.. pc=.. lr=..` (+ the mapped library)
    # and _exit()s.  Ordering against shipped handlers is NOT guaranteed -- see
    # notes/nav-holder-run-2026-12-07.md §5.2 for the fallbacks.
    if [ "${NAC_RT_CRASH_PRELOAD:-0}" = 1 ] && [ -e "$NAC_DIR/libNacCrash.so" ]; then
        if [ -n "$nac_ld" ]; then
            nac_ld="${nac_ld%%=*}=$NAC_DIR/libNacCrash.so:${nac_ld#*=}"
        else
            nac_ld="LD_PRELOAD=$NAC_DIR/libNacCrash.so"
        fi
        echo "NAC_TILE_NAV_CRASH bind=preload path=$NAC_DIR/libNacCrash.so"
    elif [ "${NAC_RT_CRASH_PRELOAD:-0}" = 1 ]; then
        echo "NAC_TILE_NAV_CRASH_MISSING switch=1 path=$NAC_DIR/libNacCrash.so"
    fi
    if [ -z "$(app_pid "$navkit_bin")" ]; then

        ( cd "$nav_engine_dir" && \
          if [ "${NAC_RT_FAKE_UNITS:-0}" = "1" ] && [ -x "$nav_fake_unit" ]; then
              # PCL resolves the RCT by sd_pid_get_unit: without the fake
              # cgroup the seeded /Data/mnt-wt/navkit rows are never found
              # (the B3 "error -32"). NAC_RT_SEED_RCT_NAV provides the rows.
              /bin/sh "$nav_fake_unit" navkit.service \
                "$nav_bb" env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
                  XDG_RUNTIME_DIR=/tmp LC_ALL=C OPENSSL_CONF=/usr/lib/ssl/openssl.cnf \
                  NAVKIT_REFLECTION_PORT=$nav_reflection \
                  DBUS_SYSTEM_BUS_ADDRESS=$DBUS_SYSTEM_BUS_ADDRESS $nac_ld \
                  $nac_holder_env $nac_spy_env "$navkit_bin" >"$work/navkit.log" 2>&1 &
          else
              "$nav_bb" env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
                XDG_RUNTIME_DIR=/tmp LC_ALL=C OPENSSL_CONF=/usr/lib/ssl/openssl.cnf \
                NAVKIT_REFLECTION_PORT=$nav_reflection \
                $nac_ld $nac_holder_env $nac_spy_env "$navkit_bin" >"$work/navkit.log" 2>&1 &
          fi )
        echo "NAC_TILE_NAV_STACK launch=NavKitApp reflect=$nav_reflection"
    fi
    sleep 2
    if [ -z "$(app_pid "$genkit_bin")" ]; then
        ( cd "$nav_etc_dir" && \
          if [ "${NAC_RT_FAKE_UNITS:-0}" = "1" ] && [ -x "$nav_fake_unit" ]; then
              # genkit.service is the shipped owner of the
              # org.genivi.navigationcore.* D-Bus names; same RCT-unit reason
              # as NavKitApp above.
              /bin/sh "$nav_fake_unit" genkit.service \
                "$nav_bb" env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
                  XDG_RUNTIME_DIR=/tmp LC_ALL=C OPENSSL_CONF=/usr/lib/ssl/openssl.cnf \
                  DBUS_SYSTEM_BUS_ADDRESS=$DBUS_SYSTEM_BUS_ADDRESS $nac_ld \
                  $nac_holder_env $nac_spy_env "$genkit_bin" -c deauville-genkit-config.xml >"$work/genkit.log" 2>&1 &
          else
              "$nav_bb" env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
                XDG_RUNTIME_DIR=/tmp LC_ALL=C OPENSSL_CONF=/usr/lib/ssl/openssl.cnf \
                $nac_ld $nac_holder_env $nac_spy_env "$genkit_bin" -c deauville-genkit-config.xml >"$work/genkit.log" 2>&1 &
          fi )
        echo "NAC_TILE_NAV_STACK launch=GenKit"
    fi
    # GenKit's PCL init + provider registration takes minutes under TCG;
    # NAC_TILE_NAV_WAIT_SECS (default 20) extends the bus-name wait.
    wait_owner org.genivi.navigationcore.MapMatchedPosition \
        "${NAC_RT_NAV_WAIT_SECS:-20}" "$genkit_bin" \
        && echo "NAC_TILE_NAV_STACK ready=MapMatchedPosition" \
        || echo "NAC_TILE_NAV_STACK timeout=MapMatchedPosition"
    # 2026-12-06 (B5): with the data-only navcore provider owning
    # MapMatchedPosition, NavigationApp gets past that name and its next
    # calls are org.genivi.mapviewer.Session and
    # com.tomtom.mapdataaccess.MapDataAccessControl (GenKit's map renderer /
    # dataset names on the car; both were unowned at crash time in the
    # 2026-12-06 run 1). Opt-in so no other lane's launch timing changes:
    # wait for the full observed set and name the one that never appears.
    # These markers deliberately do NOT use the "NAC_TILE_NAV_STACK ready="
    # prefix the witness uses to decide the stack is up.
    if [ "${NAC_RT_NAV_STACK_ALL:-0}" = "1" ]; then
        for extra in org.genivi.mapviewer.Session \
                     com.tomtom.mapdataaccess.MapDataAccessControl; do
            wait_owner "$extra" "${NAC_RT_NAV_WAIT_SECS:-20}" /usr/bin/GenKit \
                && echo "NAC_TILE_NAV_EXTRA ready=$extra" \
                || echo "NAC_TILE_NAV_EXTRA timeout=$extra"
        done
    fi
}

start_cea_stack() {
    # Drive's stock unit stack (Car Easy Apps). Both are real daemons from
    # ovip-core-cea-service/-clients; start them when the drive tile is asked
    # for, so they never race the HMI's first Qt/font initialisation at boot.
    [ "${NAC_TILE_CEA_STACK:-1}" = 1 ] || return 0
    for s in "ceaservice /usr/bin/ovip/Vehicle/CeaService" "ceaclients /usr/bin/ovip/Vehicle/CeaClients"; do
        set -- $s
        n=$1; shift
        [ -x "$1" ] || continue
        [ -n "$(app_pid "$1")" ] && continue
        ( /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp "$1" >"$work/$n.log" 2>&1 & )
        echo "NAC_TILE_CEA_STACK launch=$n"
    done
    sleep 2
}

domain() {   # bus path iface.method
    dbus-send --system --print-reply --reply-timeout=5000 --dest="$1" "$2" "$3" 2>/dev/null \
        | head -3
    echo "NAC_TILE_APP_DOMAIN bus=$1 method=$3"
}

# ---- live diagnostic dump (read-only) --------------------------------------
# Prints the blocked process state (/proc/<pid>/wchan|stack|status|fd, thread
# wchans, mapped app/Qt libs) plus the D-Bus name list and the ownership of the
# dependency services each app expects. Safe while an app is alive: it sends no
# method call to any app, so it cannot change the observed show path.
app_diag_one() {   # tile
    t=$1
    p=$(app_pid "$(field "$t" bin)")
    if [ -z "$p" ]; then
        echo "NAC_APP_DIAG_ABSENT tile=$t"
        return 0
    fi
    echo "NAC_APP_DIAG pid=$p tile=$t comm=$(cat /proc/$p/comm 2>/dev/null)"
    echo "NAC_APP_DIAG_CMDLINE $(tr '\0' ' ' </proc/$p/cmdline 2>/dev/null)"
    echo "NAC_APP_DIAG_WCHAN $(cat /proc/$p/wchan 2>/dev/null)"
    echo "NAC_APP_DIAG_SYSCALL $(cat /proc/$p/syscall 2>/dev/null)"
    echo "NAC_APP_DIAG_STATUS"
    grep -aE '^(State|PPid|Threads|SigQ|SigBlk|VmRSS|VmSize):' /proc/$p/status 2>/dev/null
    echo "NAC_APP_DIAG_STACK"
    cat /proc/$p/stack 2>/dev/null
    echo "NAC_APP_DIAG_TASKS"
    for d in /proc/$p/task/*; do
        [ -d "$d" ] || continue
        echo "task=$(cat "$d/comm" 2>/dev/null) wchan=$(cat "$d/wchan" 2>/dev/null)"
    done
    echo "NAC_APP_DIAG_FD"
    ls -l /proc/$p/fd 2>/dev/null | tail -n +2 | head -40
    echo "NAC_APP_DIAG_MAPS"
    grep -aE 'ovip|Qt5|Settings|Drive|qml' /proc/$p/maps 2>/dev/null \
        | awk '{print $6}' | sort -u | head -60
}

app_diag_names() {
    echo "NAC_APP_DIAG_NAMES"
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null \
        | tr ',' '\n' | grep -aoE '"[^"]+"' | tr -d '"' \
        | grep -aE '^(com|org)\.' | sort -u
    echo "NAC_APP_DIAG_OWNERS"
    for n in \
        org.ovip.uifwk \
        com.ovip.HmiAfwk.Service \
        com.contiautomotive.Multimedia.AudioManager \
        com.contiautomotive.DisplayManager \
        com.contiautomotive.DisplayConfigurationService \
        com.contiautomotive.carinfo \
        com.contiautomotive.InfrastructureServices.DateAndTime \
        org.genivi.profile_mgmt_ctrl \
        com.ovip.afw.SensorFramework.SensorServer \
        com.ovip.hmi.DriveService \
        com.ovip.interHMI.Communication.SettingsHMI \
        com.contiautomotive.ssw.diag.ISystemConfigurationService \
        com.ovip.vehicle.dataservice \
        com.ovip.hmi.internet.InternetDataService; do
        if owned "$n"; then echo "owner=$n yes"; else echo "owner=$n no"; fi
    done
}

app_diag() {   # tile|all
    t=${1:-all}
    echo "NAC_APP_DIAG_BEGIN tile=$t"
    if [ "$t" = all ]; then
        for x in media nav settings phone apps drive climate; do app_diag_one "$x"; done
    else
        app_diag_one "$t"
    fi
    app_diag_names
    echo "NAC_APP_DIAG_LOG"
    if [ "$t" = all ]; then
        for x in media nav settings phone apps drive; do
            echo "--- $x.log"; tail -80 "$work/$x.log" 2>/dev/null
        done
    else
        tail -120 "$work/$t.log" 2>/dev/null
    fi
    echo "NAC_APP_DIAG_END tile=$t"
}

# Opt-in Media CAS data fixture (NAC_TILE_MEDIA_CAS=1).
#
# The library/track rows are read IN-PROCESS by the shipped libcas-mms from
# /var/lib/mms/<device>.db, not over D-Bus
# (notes/re/media-mock-contract-2026-12-07.md §4.2). This hook copies the
# real-format SQLite fixture that tools/prepare_rt.py packed under
# /nac/assets/media-cas/ to that exact path BEFORE MediaApp starts, and logs
# the fact. It only writes a data file into the snapshot overlay; no shipped
# byte, QML or host drawing is touched.
#
# The device id the reader is asked for is inferred, not proven (§4.2), so the
# same bytes are staged under jukebox (the local store) and under the id the
# provider advertises. Whichever name the accept line reports is the answer.
stage_media_cas() {
    [ "${NAC_TILE_MEDIA_CAS:-0}" = 1 ] || {
        echo "NAC_MEDIA_CAS_FIXTURE_OFF switch=${NAC_TILE_MEDIA_CAS:-unset}"
        return 0
    }
    # Stock-writer branch (notes/re/media-stockwriter-2026-12-07.md): when the
    # shipped indexer is going to own /var/lib/mms/<uuid>.db, staging the
    # prebuilt CAS fixture over that path would replace the writer's own output
    # with a file this package built - which is exactly the fake-DB experiment
    # run3 already answered. The CAS bytes are therefore NOT staged for the
    # device the indexer owns; the observer stays armed so the reader
    # cross-check still records the app's open.
    idx_uuid=
    if [ "${NAC_TILE_MMS_INDEX:-0}" = 1 ]; then
        idx_uuid=${NAC_TILE_MMS_INDEX_UUID:-jukebox}
        echo "NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db id=$idx_uuid"
    fi
    # In-chroot payload root (r1 read this from /nac, which does not exist
    # inside the chroot; see the stock-writer notes above).
    cas_payload=$(nac_payload_root)
    src_dir=${NAC_TILE_MEDIA_CAS_SRC:-$cas_payload/assets/media-cas}
    src=$src_dir/jukebox.db
    [ -f "$src" ] || {
        echo "NAC_MEDIA_CAS_FIXTURE_MISSING src=$src"
        return 1
    }
    target_dir=${NAC_TILE_MEDIA_CAS_DIR:-$(nac_mms_rw_dir)}
    /bin/mkdir -p "$target_dir" 2>/dev/null || {
        echo "NAC_MEDIA_CAS_FIXTURE_MKDIR_FAIL dir=$target_dir"
        return 1
    }
    rows=unknown
    man=$src_dir/jukebox.manifest.txt
    [ -f "$man" ] && rows=$(/bin/busybox sed -n 's/^rows=//p' "$man" 2>/dev/null)
    [ -n "$rows" ] || rows=unknown
    ids="jukebox"
    dev=${NAC_MMS_MOCK_DEVICE:-}
    if [ -n "$dev" ] && [ "$dev" != jukebox ]; then ids="$ids $dev"; fi
    for id in $ids; do
        case "$id" in
            ''|*[!A-Za-z0-9_.-]*) echo "NAC_MEDIA_CAS_FIXTURE_BAD_ID id=$id"; continue ;;
        esac
        if [ -n "$idx_uuid" ] && [ "$id" = "$idx_uuid" ]; then
            # Left absent on purpose: the real writer creates it.
            continue
        fi
        dst=$target_dir/$id.db
        if /bin/cp "$src" "$dst" 2>/dev/null; then
            /bin/chmod 0644 "$dst" 2>/dev/null
            sha=$(/bin/busybox sha256sum "$dst" 2>/dev/null | /bin/busybox awk '{print $1}')
            echo "NAC_MEDIA_CAS_FIXTURE_READY path=$dst rows=$rows sha256=${sha:-unknown} src=$src"
        else
            echo "NAC_MEDIA_CAS_FIXTURE_COPY_FAIL path=$dst src=$src"
        fi
    done
    return 0
}

# Phone tile stack: hfc (audio routing) + the shipped TelephonyService +
# (opt-in) the data-only plugin stand-in.  Replaces the earlier empty stub:
# before it, `phone` started PhoneApplication with no telephony stack at all.
start_phone_stack() {
    [ "${NAC_TILE_PHONE_STACK:-1}" = 1 ] || return 0
    # The plugin must own the name before TelephonyService scans the bus:
    # otherwise the loader has no plugin and the parent SetActivation takes its
    # "no plugin for that phoneID" branch (TelephonyService 0x63ee4).
    #
    # FAIL LOUD (phone run14 prep, 2026-12-07): this call's exit status used to
    # be discarded, so a stand-in that never armed (mode never reached the
    # guest -> "off", knob typo -> BAD_MODE, .so missing, bus name taken)
    # produced a silent run: TelephonyService came up with no plugin, the probe
    # answered reqError=4 or not at all, and the host read NO_DATA as if the
    # D-Bus contract had failed. Every one of those cases is now a decisive
    # NAC_TILE_PHONE_PROVIDER_ARMED arm=0 reason=<why> line on the console
    # (cconsole, because the launcher stdout is a RAM file).
    nac_phone_arm_rc=0
    start_phone_provider
    nac_phone_arm_rc=$?
    _phone_mode=${NAC_TILE_PHONE_MODE:-off}
    _phone_arm=0
    case "$_phone_mode" in
        # An explicit `off`/unset is the historic lane: nothing was asked for,
        # so "not armed" is correct and must not read as a failure.
        off|"") _phone_why=disabled ;;
        *) if [ "$nac_phone_arm_rc" = 0 ]; then
               _phone_arm=1; _phone_why=armed
           else
               _phone_why=provider_failed_rc${nac_phone_arm_rc}
           fi ;;
    esac
    echo "NAC_TILE_PHONE_PROVIDER_ARMED arm=$_phone_arm mode=$_phone_mode reason=$_phone_why rc=$nac_phone_arm_rc"
    cconsole "NAC_TILE_PHONE_PROVIDER_ARMED arm=$_phone_arm mode=$_phone_mode reason=$_phone_why rc=$nac_phone_arm_rc"
    if [ "$_phone_arm" = 0 ] && [ "$_phone_why" != disabled ]; then
        # The fixture was ASKED for and did not arrive: no probe, no app claim.
        echo "NAC_TILE_PHONE_PROVIDER_NOT_ARMED mode=$_phone_mode no_probe=1"
        cconsole "NAC_TILE_PHONE_PROVIDER_NOT_ARMED mode=$_phone_mode no_probe=1"
        return 1
    fi
    if [ -x /usr/bin/hfc ] && [ -z "$(app_pid /usr/bin/hfc)" ]; then
        ( /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp \
            DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" DBUS_SESSION_BUS_ADDRESS="$NAC_BUS" \
            LD_LIBRARY_PATH=/usr/lib/ /usr/bin/hfc 1 >"$work/hfc.log" 2>&1 & )
        echo "NAC_TILE_PHONE_STACK launch=hfc"
    fi
    if [ -x /usr/bin/TelephonyService ] && [ -z "$(app_pid /usr/bin/TelephonyService)" ]; then
        # TelephonyService imports the shipped persistence client and resolves
        # its resources through sd_pid_get_unit; the real unit is
        # oip-pi-telephonyservice.service (WatchdogSec=10, BusName=
        # com.contiautomotive.TelephonyService). Started outside that unit it
        # exited before owning the name and never called the plugin (app-phone
        # run1/run2: empty telephony.log, bus name absent, zero
        # NAC_PHONE_MOCK_CALL). nac-fake-unit.sh is the cgroup stand-in the nav
        # stack already uses: no library is patched and the process really runs
        # in that unit. The rc lands in telephony.log so "exited" and "blocked
        # before RequestName" stay distinguishable.
        ( /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp NAC_RT_FAKE_UNITS="${NAC_RT_FAKE_UNITS:-1}" \
            DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" DBUS_SESSION_BUS_ADDRESS="$NAC_BUS" \
            /bin/sh "$NAC_DIR/nac-fake-unit.sh" oip-pi-telephonyservice.service \
            /usr/bin/TelephonyService >"$work/telephony.log" 2>&1
          echo "NAC_TILE_PHONE_TELEPHONY_EXIT rc=$?" >>"$work/telephony.log" ) &
        echo "NAC_TILE_PHONE_STACK launch=TelephonyService unit=oip-pi-telephonyservice.service"
    fi
    sleep 2
    for _pb in /usr/bin/hfc /usr/bin/TelephonyService; do
        _pp=$(app_pid "$_pb")
        echo "NAC_TILE_PHONE_STACK_ALIVE bin=${_pb##*/} pid=${_pp:-0}"
    done
    # Readiness gate on the stock interface: PhoneApplication starts right
    # after this function and under TCG the plugin scan can still be running.
    # Wait (bounded) until TelephonyService's own GetPhoneDeviceList reports a
    # device, so the shipped app's PhoneApi sees the list at startup instead
    # of caching the disconnected state. Read-only stock call.
    _pi=0
    _devs=0
    while [ "$_pi" -lt "${NAC_TILE_PHONE_READY_SECS:-20}" ]; do
        _out=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=1500 \
            --dest=com.contiautomotive.TelephonyService \
            /com/contiautomotive/TelephonyService/TSObject \
            com.contiautomotive.TelephonyService.PluginManager.GetPhoneDeviceList \
            2>/dev/null)
        _devs=$(echo "$_out" | /bin/busybox grep -a 'uint16' \
            | /bin/busybox head -1 | /bin/busybox awk '{print $2}')
        [ -n "$_devs" ] && [ "$_devs" -ge 1 ] 2>/dev/null && break
        _pi=$((_pi+1)); sleep 1
    done
    echo "NAC_TILE_PHONE_STACK devices=${_devs:-0} wait=${_pi}s"
    # Activation preflight (D6 discriminator). Only the paired fixture drives
    # it; no-phone keeps the real disconnected state. See phone_activation_probe.
    [ "${NAC_TILE_PHONE_MODE:-off}" = paired ] && phone_activation_probe
    return 0
}

# One-line, parseable readout of the parent PluginManager for ONE phoneID key.
# All replies are the shipped TelephonyService's own; nothing is synthesised.
#   NAC_PHONE_PROBE key='<key>' activation=<i|?> connection=<i|?> type=<i|?>
# A missing int leaves '?' so a timeout can never look like a value.
phone_probe() {   # key
    _ts=/com/contiautomotive/TelephonyService/TSObject
    _pm=com.contiautomotive.TelephonyService.PluginManager
    _pa=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=com.contiautomotive.TelephonyService "$_ts" \
        $_pm.GetActivation string:"$1" 2>&1 \
        | /bin/busybox grep -a 'int32' | /bin/busybox head -1 \
        | /bin/busybox awk '{print $2}')
    _pc=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=com.contiautomotive.TelephonyService "$_ts" \
        $_pm.GetDeviceConnection string:"$1" 2>&1 \
        | /bin/busybox grep -a 'int32' | /bin/busybox head -1 \
        | /bin/busybox awk '{print $2}')
    _pt=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=com.contiautomotive.TelephonyService "$_ts" \
        $_pm.GetPhoneType string:"$1" 2>&1 \
        | /bin/busybox grep -a 'int32' | /bin/busybox head -1 \
        | /bin/busybox awk '{print $2}')
    echo "NAC_PHONE_PROBE key='$1' activation=${_pa:-?} connection=${_pc:-?} type=${_pt:-?}"
}

# The §9 discriminator (notes/re/phone-telephony-contract-2026-12-07.md):
# parent PluginManager.SetActivation(phoneID: s, activ: b) -> (reqError: i).
#   reqError=0  -> the handler had a plugin for that key and forwarded the
#                  request (TelephonyService 0x63f18 -> 0x63f20);
#   reqError=4  -> the handler has no plugin for that key (0x63ee0/0x63ee4).
# keys probed, in order: NAC_TILE_PHONE_KEYS (host override), then the first
# aggregate list entry TelephonyService itself reports, then the three
# literals the RE note pins (object path, plugin object, bus name).
#   NAC_TILE_PHONE_ACTIVATE try=<n> key='<k>' reqError=<i|?>
#   NAC_TILE_PHONE_AGGREGATE try=<n> key='<k>' activation=<i|?> connection=<i|?> type=<i|?> list=[<name>,<connection>,<type>]
#   NAC_PHONE_MOCK_SET_ACTIVATION active=1 (from the stand-in, proves forward)
phone_activation_probe() {
    _ts=/com/contiautomotive/TelephonyService/TSObject
    _pm=com.contiautomotive.TelephonyService.PluginManager
    _agg=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=4000 \
        --dest=com.contiautomotive.TelephonyService "$_ts" \
        $_pm.GetPhoneDeviceList 2>&1)
    _first=$(echo "$_agg" | /bin/busybox grep -a 'string "' \
        | /bin/busybox head -1 | /bin/busybox sed \
        's/.*string "\([^"]*\)".*/\1/' 2>/dev/null)
    _keys=${NAC_TILE_PHONE_KEYS:-}
    [ -n "$_first" ] && _keys="$_first ${_keys:+$_keys }"
    if [ "${NAC_TILE_PHONE_KEY_PROBE:-0}" = 1 ]; then
        _keys="$_keys /com/contiautomotive/Telephony/BtObject0 \
/com/contiautomotive/PhonePlugin_BT/PPObject com.contiautomotive.PhonePlugin_BT"
    fi
    [ -n "$_keys" ] || _keys=com.contiautomotive.PhonePlugin_BT
    _want=${NAC_PHONE_MOCK_DEVICE_CONNECTION:-2}
    _n=0
    for _k in $_keys; do
        _set=$(/usr/bin/dbus-send --system --print-reply \
            --reply-timeout=4000 \
            --dest=com.contiautomotive.TelephonyService "$_ts" \
            $_pm.SetActivation string:"$_k" boolean:true 2>&1)
        _err=$(echo "$_set" | /bin/busybox grep -a 'int32' \
            | /bin/busybox head -1 | /bin/busybox awk '{print $2}')
        echo "NAC_TILE_PHONE_ACTIVATE try=$_n key='$_k' reqError=${_err:-?}"
        _agg=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=4000 \
            --dest=com.contiautomotive.TelephonyService "$_ts" \
            $_pm.GetPhoneDeviceList 2>&1)
        # list=[<name>,<connection>,<type>]: fixed order, no reply header, so
        # tools/phone_readout.py can parse it (the raw reply header is what
        # made the old list=... unreadable).  The two fields come from two
        # shipped calls, not from one aggregate member: the list entry's own
        # head string (a(sis) = phoneId, phoneType, name -> telephony.log for
        # the full struct) and the parent's GetDeviceConnection for that
        # phoneId.  Logged as-is so a reader never has to guess.
        _name=$(echo "$_agg" | /bin/busybox grep -a 'string "' \
            | /bin/busybox head -1 | /bin/busybox sed \
            's/.*string "\([^"]*\)".*/\1/' 2>/dev/null)
        _ty=$(echo "$_agg" | /bin/busybox grep -a 'int32' \
            | /bin/busybox head -1 | /bin/busybox awk '{print $2}')
        _co=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
            --dest=com.contiautomotive.TelephonyService "$_ts" \
            $_pm.GetDeviceConnection string:"${_name:-$_k}" 2>&1 \
            | /bin/busybox grep -a 'int32' | /bin/busybox head -1 \
            | /bin/busybox awk '{print $2}')
        echo "NAC_TILE_PHONE_AGGREGATE try=$_n key='$_k' activation=${_err:-?} connection=${_co:-?} type=${_ty:-?} list=[${_name:-?},${_co:-?},${_ty:-?}]"
        phone_probe "$_k"
        _pc=${_co:-?}
        # Stop at the first key the parent accepted AND that reports the
        # fixture's connected state: further SetActivation calls on other keys
        # would only add noise (and a second activation request to a plugin
        # that is already there).
        [ "${_err:-?}" = 0 ] && [ "${_pc:-?}" = "$_want" ] && break
        _n=$((_n+1))
    done
    return 0
}

# Opt-in Media content provider (NAC_TILE_MMS_MODE=mock).
#
# The knob is NAC_TILE_*-prefixed on purpose: only NAC_TILE_*/NAC_RT_TILE_*/
# NAC_HOME_* vars ride the gate's typed `export ...` preamble, so a plain
# NAC_MMS_MODE never reached this launcher (data-fleet-2: mock built and packed
# but never started, /tmp/nac-mms-mock.log absent). NAC_MMS_MODE stays accepted
# as an alias for callers that already use it.
#
# The Media tile's content path is MediaApp -> IMediaServices ->
# libAfwMediaAppFrameworkService -> system bus com.contiautomotive.Multimedia
# (the name /usr/bin/mms owns on the car). This hook starts the stand-in
# provider libNacMmsMock.so in a sacrificial busybox sleep and *waits* until it
# owns that name, because the app builds its framework proxies at start-up: a
# provider that appears later is no provider at all. The mock itself stands
# down (NAC_MMS_MOCK_NAME_BUSY) if the real mms already owns the name.
#
# No app is replaced: every pixel still comes from the shipped MediaApp. See
# notes/data-providers-2026-11-29.md §A.
start_media_provider() {
    # Report what this shell actually sees, so a missing knob is a measured
    # fact in the console rather than an inference (data-fleet-2/3 both showed a
    # silent early return with no trace of which value arrived).
    echo "NAC_MMS_PROVIDER_ENV mode=${NAC_TILE_MMS_MODE:-unset} alias=${NAC_MMS_MODE:-unset} diagenv=$([ -f /tmp/nac-tile-diag.env ] && echo present || echo absent)"
    [ "${NAC_TILE_MMS_MODE:-${NAC_MMS_MODE:-off}}" = mock ] || {
        echo "NAC_MMS_PROVIDER_OFF mode=${NAC_TILE_MMS_MODE:-unset}"
        return 0
    }
    [ -e "$NAC_DIR/libNacMmsMock.so" ] || {
        echo "NAC_MMS_PROVIDER_MISSING path=$NAC_DIR/libNacMmsMock.so"
        return 1
    }
    if owned com.contiautomotive.Multimedia; then
        echo "NAC_MMS_PROVIDER_PREOWNED name=com.contiautomotive.Multimedia"
        return 0
    fi
    old=$(cat /tmp/nac-mms-mock.pid 2>/dev/null)
    [ -n "$old" ] && kill "$old" 2>/dev/null
    DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" \
        NAC_MMS_MOCK_DEVICE="${NAC_MMS_MOCK_DEVICE:-USBMassStorage}" \
        NAC_MMS_MOCK_TRACKS="${NAC_MMS_MOCK_TRACKS:-}" \
        NAC_MMS_MOCK_ALBUM="${NAC_MMS_MOCK_ALBUM:-}" \
        NAC_MMS_MOCK_ARTIST="${NAC_MMS_MOCK_ARTIST:-}" \
        LD_PRELOAD="$NAC_DIR/libNacMmsMock.so" \
        /bin/busybox sleep 900 >/tmp/nac-mms-mock.log 2>&1 &
    echo $! >/tmp/nac-mms-mock.pid
    echo "NAC_MMS_PROVIDER_START pid=$! mode=mock"
    i=0
    while [ "$i" -lt 20 ]; do
        if /bin/busybox grep -q 'NAC_MMS_MOCK_NAME_OWNED' /tmp/nac-mms-mock.log 2>/dev/null; then
            echo "NAC_MMS_PROVIDER_READY name=com.contiautomotive.Multimedia secs=$((i/2))"
            return 0
        fi
        if /bin/busybox grep -q 'NAC_MMS_MOCK_NAME_BUSY' /tmp/nac-mms-mock.log 2>/dev/null; then
            echo "NAC_MMS_PROVIDER_BUSY name=com.contiautomotive.Multimedia"
            return 1
        fi
        i=$((i+1)); sleep 0.5
    done
    echo "NAC_MMS_PROVIDER_TIMEOUT secs=10"
    return 1
}

# ---- Phone tile: data-only Bluetooth phone-plugin provider (opt-in) --------
#
# NAC_TILE_PHONE_MODE=paired|no-phone starts the data-only stand-in
# libNacPhoneMock.so on the *plugin* boundary the shipped TelephonyService
# aggregates.  Nothing is replaced: PhoneApplication, TelephonyService and hfc
# stay the shipped binaries; the stand-in answers only the
# com.contiautomotive.PhonePlugin.* contract pinned by tools/
# phone_service_contract.py and notes/re/phone-telephony-contract-2026-12-07.md
# §4.  Default `off` keeps the historic run unchanged (no stand-in started).
#
# The knob is NAC_TILE_*-prefixed on purpose: only NAC_TILE_*/NAC_RT_TILE_*/
# NAC_HOME_* vars ride the gate's typed export preamble into the guest, and
# qemu_rt3's verbatim list carries the NAC_PHONE_MOCK_* ones (same trap
# NAC_TILE_MMS_MODE hit, data-fleet-2..7).
#
# Sweep knobs (all data-only, all echoed as fixture):
#   NAC_PHONE_MOCK_DEVICE_CONNECTION   i reported by DeviceConnectionChanged
#   NAC_PHONE_MOCK_TYPE_SWEEP          comma list re-announced in a sweep
#   NAC_PHONE_MOCK_ACTIVATION          initial activation bool (default=mode)
start_phone_provider() {
    mode=${NAC_TILE_PHONE_MODE:-off}
    echo "NAC_PHONE_PROVIDER_ENV mode=$mode diagenv=$([ -f /tmp/nac-tile-diag.env ] && echo present || echo absent)"
    case "$mode" in
        off|"")
            echo "NAC_PHONE_PROVIDER_OFF mode=${mode:-unset}"
            return 0
            ;;
        paired|no-phone) ;;
        *)
            echo "NAC_PHONE_PROVIDER_BAD_MODE mode=$mode"
            return 1
            ;;
    esac
    [ -e "$NAC_DIR/libNacPhoneMock.so" ] || {
        echo "NAC_PHONE_PROVIDER_MISSING path=$NAC_DIR/libNacPhoneMock.so"
        return 1
    }
    if owned com.contiautomotive.PhonePlugin_BT; then
        echo "NAC_PHONE_PROVIDER_PREOWNED name=com.contiautomotive.PhonePlugin_BT"
        return 0
    fi
    old=$(cat /tmp/nac-phone-mock.pid 2>/dev/null)
    [ -n "$old" ] && kill "$old" 2>/dev/null
    DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" \
        NAC_PHONE_MOCK_MODE="$mode" \
        NAC_PHONE_MOCK_NAME="${NAC_PHONE_MOCK_NAME:-Pixel 7}" \
        NAC_PHONE_MOCK_MODEL="${NAC_PHONE_MOCK_MODEL:-Pixel 7}" \
        NAC_PHONE_MOCK_MANUFACTURER="${NAC_PHONE_MOCK_MANUFACTURER:-Google}" \
        NAC_PHONE_MOCK_SW_VERSION="${NAC_PHONE_MOCK_SW_VERSION:-14.0-fixture}" \
        NAC_PHONE_MOCK_IMEI="${NAC_PHONE_MOCK_IMEI:-353918070000010}" \
        NAC_PHONE_MOCK_OPERATOR="${NAC_PHONE_MOCK_OPERATOR:-Fixture Mobile}" \
        NAC_PHONE_MOCK_MAC="${NAC_PHONE_MOCK_MAC:-3c:5a:b4:11:22:33}" \
        NAC_PHONE_MOCK_DEVICE_CONNECTION="${NAC_PHONE_MOCK_DEVICE_CONNECTION:-2}" \
        NAC_PHONE_MOCK_TYPE_SWEEP="${NAC_PHONE_MOCK_TYPE_SWEEP:-}" \
        NAC_PHONE_MOCK_ACTIVATION="${NAC_PHONE_MOCK_ACTIVATION:-}" \
        LD_PRELOAD="$NAC_DIR/libNacPhoneMock.so" \
        /bin/busybox sleep 900 >/tmp/nac-phone-mock.log 2>&1 &
    echo $! >/tmp/nac-phone-mock.pid
    echo "NAC_PHONE_PROVIDER_START pid=$! mode=$mode"
    i=0
    while [ "$i" -lt 20 ]; do
        if /bin/busybox grep -q 'NAC_PHONE_MOCK_NAME_OWNED' /tmp/nac-phone-mock.log 2>/dev/null; then
            echo "NAC_PHONE_PROVIDER_READY name=com.contiautomotive.PhonePlugin_BT secs=$((i/2))"
            return 0
        fi
        if /bin/busybox grep -q 'NAC_PHONE_MOCK_NAME_BUSY' /tmp/nac-phone-mock.log 2>/dev/null; then
            echo "NAC_PHONE_PROVIDER_BUSY name=com.contiautomotive.PhonePlugin_BT"
            return 1
        fi
        i=$((i+1)); sleep 0.5
    done
    echo "NAC_PHONE_PROVIDER_TIMEOUT secs=10"
    return 1
}

# Opt-in stock-writer indexer (NAC_TILE_MMS_INDEX=1).
#
# The Media app's track rows are read IN-PROCESS from /var/lib/mms/<id>.db, and
# run3 proved the app never creates that DB (zero NAC_CAS_SEED open_req at all
# three moments). The only writer in the image that can produce it is the
# shipped local-store indexer /usr/bin/media-player run as `jukebox-player`
# (notes/re/media-stockwriter-2026-12-07.md §1-§3): it walks
# /etc/mms.conf jukebox_path and inserts basic_track_data rows (class 0x100).
#
# ---- run r1 (2026-12-07, slot 5) root causes, fixed here ------------------
# r1 produced no rows for two harness reasons, not indexer reasons:
#
#  (1) WRONG ROOT FOR THE FIXTURE.  This launcher runs INSIDE the guest chroot
#      (/mnt/root, enter-guest-rt.sh line 23: `chroot /mnt/root /bin/sh ...`),
#      while the payload is packed at /nac and copied to /tmp/nac *in the
#      initramfs*.  r1 read its fixture from /nac/assets/media-jukebox, i.e.
#      /mnt/root/nac/... does not exist -> NAC_MEDIA_JUKEBOX_TREE_MISSING, no
#      tree staged at /media/datastore_rw/jukebox, nothing to index.  Fix:
#      resolve the payload root the way every other in-chroot hook does
#      ($NAC_DIR/../assets -> /tmp/nac/assets), with /nac as a fallback and a
#      host-injectable override, and log the candidates it tried.
#
#  (2) DB DIRECTORY NEVER CREATED.  /var/lib/mms is created at boot by
#      /etc/tmpfiles.d/mms.conf, which only runs under stock systemd; the
#      diagnostic lane mounts a fresh tmpfs on /var and never runs it, so the
#      directory is absent.  The indexer's libc open(O_CREAT) then fails with
#      ENOENT (its sqlite open reports SQLITE_CANTOPEN), which is r1's
#      `create rc=-1`.  Fix: create mms_rw_dir owner-writable before the start
#      (the exact path from /etc/mms.conf, projected into the chroot when the
#      rootfs is visible at /mnt/root), and log the result so a failure is a
#      measured fact.
#
# Both fixes are host-side/GUEST-FILESYSTEM STAGING ONLY: they create a
# directory in a tmpfs overlay and copy fixture bytes into the tree path the
# shipped writer already reads.  No firmware rootfs byte, QML file or binary is
# touched; the writer, its config and its code are stock.  The S1 gap (no
# shipped starter for jukebox-player in this image) is unchanged and must be
# labelled in any pass evidence.
#
# This hook:
#   1. stages the tree (stage_media_jukebox below) and logs how many files
#      landed, how many were seen by a direct opendir and how many directories
#      were walked,
#   2. makes an argv[0] alias in RAM (/tmp/nac/jukebox-player -> the SHIPPED
#      /usr/bin/media-player) because the alias is absent from the image,
#   3. creates and verifies the DB directory,
#   4. starts it with LD_PRELOAD=libNacMmsIndex.so so the DB create/write, the
#      stat probes and the tree walk are observed,
#   5. logs NAC_MMS_INDEX_START either way, so an armed-but-not-packed library
#      is a measured fact.

# Payload root visible from inside the guest chroot.  Ordered: explicit
# override, the chroot copy of the payload ($NAC_DIR is /tmp/nac in the same
# namespace), the initramfs path (only reachable if a hook runs unchrooted).
nac_payload_root() {
    if [ -n "${NAC_TILE_PAYLOAD_ROOT:-}" ]; then
        echo "$NAC_TILE_PAYLOAD_ROOT"
        return 0
    fi
    if [ -d "$NAC_DIR/../assets" ]; then
        echo "$NAC_DIR/.."
        return 0
    fi
    [ -d /nac/assets ] && { echo /nac; return 0; }
    for c in /tmp/nac /mnt/root/tmp/nac /mnt/root/nac; do
        [ -d "$c/assets" ] && { echo "$c"; return 0; }
    done
    echo "$NAC_DIR/.."
}

# The mms_rw_dir the shipped writer formats its DB path from (/etc/mms.conf
# mms_rw_dir=/var/lib/mms).  Resolved from the stock config inside the same
# namespace, so a config change moves both sides together.
nac_mms_rw_dir() {
    mms_cfg=${NAC_TILE_MMS_CONF:-/etc/mms.conf}
    dir=
    if [ -f "$mms_cfg" ]; then
        # Pure shell, no pipeline: a missing tool must never quietly turn the
        # config value into the default. IFS splits the line, so both
        # "mms_rw_dir=/x" and "mms_rw_dir = /x" land on the same words; the
        # first later word is the path.
        while IFS='=' read -r mms_k mms_v; do
            # shellcheck disable=SC2086  # word splitting is the point here
            set -- $mms_k
            [ "${1:-}" = "mms_rw_dir" ] || continue
            shift
            # shellcheck disable=SC2086  # word splitting is the point here
            set -- $mms_v "$@"
            dir=${1:-}
            [ -n "$dir" ] && break
        done <"$mms_cfg"
    fi
    [ -n "$dir" ] || dir=/var/lib/mms
    echo "$dir"
}

# Create the DB directory in the namespace the INDEXER will run in.  When the
# rootfs is mounted at /mnt/root but this shell is not chrooted into it, /var is
# the initramfs tmpfs and the writer would still see a missing directory: the
# path is therefore also projected onto the rootfs mount.  Mirrors the
# /etc/tmpfiles.d/mms.conf entry (d /var/lib/mms 0770 media media -), without
# assuming the media group exists (best effort, logged).
nac_ensure_dbdir() {   # dir
    out=0
    targets=$1
    # Only a chrooted shell need not repeat the path under the rootfs mount.
    [ -d /mnt/root/bin ] && targets="$1 /mnt/root$1"
    for d in $targets; do
        case "$d" in *//*) d=$(echo "$d" | /bin/busybox sed 's#//*#/#g') ;; esac
        if [ -d "$d" ]; then
            st=exists
        elif /bin/mkdir -p "$d" 2>/dev/null; then
            /bin/chmod 0770 "$d" 2>/dev/null
            st=created
        else
            st=FAILED
        fi
        w=0
        [ -w "$d" ] && w=1
        echo "NAC_MMS_INDEX_DBDIR path=$d state=$st writable=$w"
        [ "$st" = FAILED ] && out=1
    done
    return $out
}

stage_media_jukebox() {
    [ "${NAC_TILE_MMS_INDEX:-0}" = 1 ] || {
        echo "NAC_MEDIA_JUKEBOX_TREE_OFF switch=${NAC_TILE_MMS_INDEX:-unset}"
        return 0
    }
    payload=$(nac_payload_root)
    echo "NAC_MEDIA_JUKEBOX_TREE_VIEW cwd=$(pwd) nacdir=$NAC_DIR payload=$payload chrooted=$([ -d /mnt/root/bin ] && echo cfgroot_visible || echo no_rootfs_mount)"
    src_dir=${NAC_TILE_MEDIA_JBX_SRC:-$payload/assets/media-jukebox}
    man=$src_dir/jukebox-tree.manifest.json
    [ -f "$man" ] || {
        echo "NAC_MEDIA_JUKEBOX_TREE_MISSING src=$src_dir payload=$payload"
        for c in "$src_dir" "$NAC_DIR/../assets/media-jukebox" \
                 /nac/assets/media-jukebox /tmp/nac/assets/media-jukebox \
                 /mnt/root/tmp/nac/assets/media-jukebox; do
            n=0
            [ -d "$c" ] && n=$(/bin/busybox ls "$c" 2>/dev/null | /bin/busybox wc -l)
            [ -f "$c" ] && n=1
            echo "NAC_MEDIA_JUKEBOX_TREE_CANDIDATE path=$c present=$([ -d "$c" ] && echo 1 || echo 0) entries=${n:-0}"
        done
        return 1
    }
    root=${NAC_TILE_MEDIA_JBX_ROOT:-/media/datastore_rw/jukebox}
    # The tree root and everything the app's root regex derives from it must be
    # writable; /media is a tmpfs, so this only ever touches the overlay.
    /bin/mkdir -p "$root" 2>/dev/null
    files=0
    # Copy the tree byte for byte; the manifest's per-file sha256 is what the
    # witness re-verifies on the host side from the committed manifest.
    for d in "$src_dir"/*; do
        [ -d "$d" ] || continue
        base=${d##*/}
        /bin/mkdir -p "$root/$base" 2>/dev/null || continue
        for f in "$d"/*; do
            [ -f "$f" ] || continue
            /bin/cp "$f" "$root/$base/${f##*/}" 2>/dev/null || continue
            files=$((files + 1))
        done
    done
    # The key and the value are built at run time so neither can be mistaken
    # for shell syntax; no pipeline, no sed: the value is cross-checked by hand
    # against the packed manifest and must never be silently empty.
    dig=unknown
    if [ -f "$man" ]; then
        key=$(printf '%s%s%s' '"' 'tree_sha256' '"')
        while IFS= read -r dl; do
            case "$dl" in
                *"$key"*)
                    dig=${dl#*"$key"}
                    dig=${dig#*\"}
                    dig=${dig%%\"*}
                    break
                    ;;
            esac
        done <"$man"
    fi
    [ -n "$dig" ] || dig=unknown
    # Proof the tree is reachable the way the indexer will reach it: a direct
    # opendir of the root plus the directory count.  r1 could not tell "staged
    # nowhere" from "staged where the writer cannot see"; this line does.
    dirs_seen=0
    for d in "$root"/*/; do [ -d "$d" ] && dirs_seen=$((dirs_seen + 1)); done
    files_seen=0
    for d in "$root"/*/*; do [ -f "$d" ] && files_seen=$((files_seen + 1)); done
    echo "NAC_MEDIA_JUKEBOX_TREE_READY path=$root files=$files seen=$files_seen dirs=$dirs_seen tree_sha256=${dig:-unknown} src=$src_dir cwd=$(pwd) chroot_root=$([ -d /mnt/root/bin ] && echo /mnt/root || echo none)"
    [ "$files_seen" -gt 0 ] || {
        echo "NAC_MEDIA_JUKEBOX_TREE_UNREADABLE path=$root src=$src_dir"
        return 1
    }
    return 0
}

# The manager watches Plugin.Instance%d names via NameOwnerChanged. The
# player selects jukebox mode from argv[0]. Keep it alive while Media runs.
start_live_jukebox() (
    owned com.contiautomotive.Multimedia || {
        echo "NAC_MMS_JUKEBOX_SKIP reason=no_owner"
        return 1
    }
    NAC_TILE_MMS_INDEX=1
    NAC_TILE_MEDIA_JBX_ROOT=/media/datastore_rw/jukebox
    stage_media_jukebox || return 1
    nac_ensure_dbdir "$(nac_mms_rw_dir)" || return 1
    # Opt-in CAS open observer for the SHIPPED indexer (NAC_TILE_MEDIA_CAS=1,
    # the same knob that arms the observer in the MediaApp tile and in the
    # shipped mms daemon).  The indexer opens /var/lib/mms/jukebox.db itself
    # (media-player has four BL call sites to MMS_DB_open_database@plt;
    # notes/re/media-stockwriter-2026-12-07.md 1.2), and this lane previously
    # started it with no observer at all, so its real open was invisible to
    # the witness.  The observer only logs and forwards; env -i below keeps
    # NAC_RT_CAS_SEED_DB unset, so the open is never redirected.
    jbx_cas_lib=${NAC_TILE_CAS_SEED_LIB:-$NAC_DIR/libNacCasSeed.so}
    jbx_cas_preload=
    if [ "${NAC_TILE_MEDIA_CAS:-0}" = "1" ]; then
        if [ -f "$jbx_cas_lib" ]; then
            jbx_cas_preload=$jbx_cas_lib
            echo "NAC_MMS_JUKEBOX_CAS preload=1 lib=$jbx_cas_lib"
        else
            echo "NAC_MMS_JUKEBOX_CAS preload=0 lib=$jbx_cas_lib missing=1"
        fi
    else
        echo "NAC_MMS_JUKEBOX_CAS preload=0 reason=knob-off"
    fi
    player=$NAC_DIR/jukebox-player
    pidfile=$work/jukebox.pid
    pid=$(cat "$pidfile" 2>/dev/null)
    if [ -z "$pid" ] || ! kill -0 "$pid" 2>/dev/null; then
        /bin/ln -sf /usr/bin/media-player "$player" || return 1
        /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" PULSE_RUNTIME_PATH=/var/run/pulse \
            LD_PRELOAD="$jbx_cas_preload" \
            "$player" -u jukebox \
            >"$work/jukebox.log" 2>&1 &
        pid=$!
        echo "$pid" >"$pidfile"
        echo "NAC_MMS_JUKEBOX_START pid=$pid"
    fi
    attempt=0
    while [ "$attempt" -lt 20 ]; do
        attempt=$((attempt + 1))
        reply=$(dbus-send --system --print-reply --reply-timeout=2000 \
            --dest=com.contiautomotive.Multimedia /com/contiautomotive/Multimedia \
            com.contiautomotive.Multimedia.Manager.ListDevices int32:0 2>&1)
        rc=$?
        kill -0 "$pid" 2>/dev/null || break
        if [ "$rc" = 0 ] && printf '%s\n' "$reply" | awk '
            /struct \{/ { inside=1 }
            inside && $1=="string" && $2=="\"jukebox\"" { matched=1 }
            /\}/ { if (inside && matched) found=1; inside=matched=0 }
            END { exit !found }'; then
            echo "NAC_MMS_JUKEBOX_LISTED pid=$pid attempt=$attempt"
            printf '%s\n' "$reply" | sed 's/^/NAC_MMS_JUKEBOX_REPLY /'
            return 0
        fi
        sleep 1
    done
    echo "NAC_MMS_JUKEBOX_UNCONFIRMED pid=$pid rc=$rc reply=$reply"
    tail -12 "$work/jukebox.log" 2>/dev/null
    return 1
)

start_media_indexer() {
    [ "${NAC_TILE_MMS_INDEX:-0}" = 1 ] || {
        echo "NAC_MMS_INDEX_OFF switch=${NAC_TILE_MMS_INDEX:-unset}"
        return 0
    }
    uuid=${NAC_TILE_MMS_INDEX_UUID:-jukebox}
    alias=$NAC_DIR/jukebox-player
    # The DB directory the writer formats <mms_rw_dir>/<uuid>.db from.  Created
    # before the start because no tmpfiles/systemd runs in this lane (r1: the
    # create failed with the directory absent).
    rwdir=$(nac_mms_rw_dir)
    dbdir_rc=0
    nac_ensure_dbdir "$rwdir" || dbdir_rc=1
    db=$rwdir/$uuid.db
    # A file left by an earlier attempt in this boot would hide whether THIS
    # writer created it (run r1 left no file, but the guard is what keeps a
    # later run honest). Only in the DB directory, only the indexer's own uuid.
    if [ -f "$db" ]; then
        echo "NAC_MMS_INDEX_STALE_DB path=$db size=$(/bin/busybox wc -c <"$db" 2>/dev/null)"
    fi
    preload=""
    if [ -e "$NAC_DIR/libNacMmsIndex.so" ]; then
        preload=$NAC_DIR/libNacMmsIndex.so
        echo "NAC_TILE_MMS_INDEX tile=media preload=1 db=$db"
    else
        echo "NAC_TILE_MMS_INDEX tile=media preload=0 db=$db missing=$NAC_DIR/libNacMmsIndex.so"
    fi
    # The shipped binary refuses to run under any other name; the alias is
    # argv[0] only, the executable is /usr/bin/media-player itself.
    /bin/ln -sf /usr/bin/media-player "$alias" 2>/dev/null || {
        echo "NAC_MMS_INDEX_ALIAS_FAIL path=$alias"
        return 1
    }
    # Positional arguments: the indexer accepts an optional list of mount
    # points; with none it falls back to mms.conf jukebox_path. "-u" names the
    # device, which is what makes the DB <mms_rw_dir>/<uuid>.db.
    args="-u $uuid"
    if [ -n "${NAC_TILE_MMS_INDEX_ARGS:-}" ]; then
        args="$args ${NAC_TILE_MMS_INDEX_ARGS}"
    fi
    # shellcheck disable=SC2086  # args is intentionally word-split
    /bin/busybox env -i \
        PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
        DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" \
        PULSE_RUNTIME_PATH=/var/run/pulse \
        NAC_MMS_INDEX_ROOT="${NAC_TILE_MEDIA_JBX_ROOT:-/media/datastore_rw/jukebox}" \
        NAC_MMS_INDEX_DBDIR="$rwdir" \
        LD_PRELOAD="$preload" \
        "$alias" $args >"$work/mms-index.log" 2>&1 &
    idx=$!
    echo $idx >"$work/mms-index.pid"
    echo "NAC_MMS_INDEX_START pid=$idx alias=jukebox-player uuid=$uuid bin=/usr/bin/media-player args=$args db=$db dbdir_ok=$([ "$dbdir_rc" = 0 ] && echo 1 || echo 0) s1_gap=no_shipped_starter_in_image"
    if [ "$dbdir_rc" != 0 ]; then
        echo "NAC_MMS_INDEX_DBDIR_FAIL dir=$rwdir"
        return 1
    fi
    # Bounded wait for the writer to report its own completion. The indexer
    # logs the sync state machine; DONE is written by the witness poll below
    # only when the DB file exists AND the process has stopped writing.
    wait_secs=${NAC_TILE_MMS_INDEX_WAIT:-90}
    i=0
    while [ "$i" -lt "$wait_secs" ]; do
        if [ -f "$db" ] && ! kill -0 "$idx" 2>/dev/null; then
            break
        fi
        i=$((i + 1))
        sleep 1
    done
    if [ ! -f "$db" ]; then
        alive=no
        kill -0 "$idx" 2>/dev/null && alive=yes
        echo "NAC_MMS_INDEX_TIMEOUT db=$db pid=$idx secs=$i alive=$alive"
        # What the indexer itself said, so the next reader does not have to
        # guess between "not started", "started and refused" and "still busy".
        /bin/busybox tail -12 "$work/mms-index.log" 2>/dev/null |
            /bin/busybox sed -e 's/^/NAC_MMS_INDEX_LOG /'
        return 1
    fi
    rows=$(/bin/busybox wc -c <"$db" 2>/dev/null)
    sha=$(/bin/busybox sha256sum "$db" 2>/dev/null | /bin/busybox awk '{print $1}')
    echo "NAC_MMS_INDEX_DONE db=$db pid=$idx bytes=${rows:-unknown} sha256=${sha:-unknown} secs=$i"
    media_report_rows "$db"
    # The DB a claim would be built on has to be readable by the Media app,
    # which runs as `media` from inside the same chroot.
    echo "NAC_MMS_INDEX_DB_MODE path=$db writable=$([ -w "$db" ] && echo 1 || echo 0) dir_writable=$([ -w "$rwdir" ] && echo 1 || echo 0)"
    media_export_db "$db" "$uuid.db" "$idx"
    return 0
}

# Is <pid> still able to write? /proc state is the answer, not kill -0: the
# indexer is this shell's child, so after it exits it can stay a zombie until
# reaped and kill -0 keeps succeeding. A zombie writes nothing.
media_writer_alive() {   # pid
    [ -n "${1:-}" ] && [ -d "/proc/$1" ] || return 1
    /bin/busybox grep -q '^State:.*zombie' "/proc/$1/status" 2>/dev/null && return 1
    return 0
}

# Row summary for the stock-writer DB (notes/re/media-stockwriter-2026-12-07.md
# §7): the shipped reader dispatches audio rows as `class & 0x100`. sqlite3 is
# a shipped-rootfs tool; when it is absent (or the read-only query fails) the
# line says so and carries the byte count - it never reports rows=0 for "not
# measured". Read-only (`mode=ro`): no DB file is written or changed.
media_report_rows() {   # db
    if [ ! -f "$1" ]; then
        echo "NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=no-db path=$1"
        return 0
    fi
    if command -v sqlite3 >/dev/null 2>&1; then
        n=$(sqlite3 "file:$1?mode=ro" \
            'SELECT COUNT(*) FROM basic_track_data WHERE (class & 256) != 0' \
            2>/dev/null)
        case "$n" in
            ''|*[!0-9]*)
                echo "NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=sqlite3-failed path=$1"
                ;;
            *)
                echo "NAC_MMS_INDEX_ROWS rows=$n class=0x100 source=db path=$1"
                ;;
        esac
    else
        echo "NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=no-sqlite3 bytes=$(/bin/busybox wc -c <"$1" 2>/dev/null) path=$1"
    fi
}

# Normal quiescence for a LIVE stock writer: the shipped indexer never
# exits (it stays as the media-player daemon after indexing), so "writer
# alive" alone is the steady state, not proof of a half-written DB (r2b:
# walk done, every -journal transaction closed with UNLINK rc=0, bytes
# stable to the 300 s wait cap - yet the export was refused). Quiescent
# here means the walk observer recorded a clean result (event=result
# ok=1 rc=0) in this boot's mms-index log AND no hot journal/WAL sidecar
# exists at this moment. Nothing is killed or signalled; the exporter
# still re-checks sidecars, verifies the SQLite magic and re-hashes
# before its trailer, so a transaction racing the export aborts
# fail-closed, never exports a mixed snapshot.
media_indexer_quiescent() {   # db log
    [ -f "${2:-}" ] || return 1
    _media_walk=$(${NAC_TILE_BUSYBOX:-/bin/busybox} grep 'NAC_MMS_INDEX_WALK event=' "$2" 2>/dev/null |
        ${NAC_TILE_BUSYBOX:-/bin/busybox} tail -n 1)
    case "$_media_walk" in
        *"event=result "*" ok=1 rc=0 "*) ;;
        *) return 1 ;;
    esac
    for _media_side in "$1-wal" "$1-journal"; do
        if [ -e "$_media_side" ] || [ -L "$_media_side" ]; then
            return 1
        fi
    done
    return 0
}

# Guest->host evidence transport for the DB snapshot (opt-in). The guest
# cannot copy into SIX_EVIDENCE (that is a HOST path): the DB rides the only
# guest->host channel, the serial console, as framed base64 with a per-chunk
# digest and a size/sha256 trailer. The host reassembles it with
# tools/media_db_transport.py. Off by default, and a refusal only names
# itself - it never invents a snapshot.
media_export_db() {   # db name [writer-pid]
    [ "${NAC_TILE_MEDIA_DB_EXPORT:-0}" = 1 ] || {
        echo "NAC_MEDIA_DB_EXPORT_OFF switch=${NAC_TILE_MEDIA_DB_EXPORT:-unset}"
        return 0
    }
    # The bounded wait above only guarantees the DB file exists; when it
    # expires the writer is usually still running, and it stays running for
    # good (it IS the media-player daemon). A live writer is exportable when
    # it is demonstrably quiescent (media_indexer_quiescent above); that
    # proves a stable snapshot, never that indexing finished or that rows
    # exist. Without quiescence the export is refused and names itself (no
    # frame -> the host decoder reports no-claim).
    if media_writer_alive "${3:-}"; then
        if ! media_indexer_quiescent "$1" "$work/mms-index.log"; then
            echo "NAC_MEDIA_DB_EXPORT_REFUSED name=$2 reason=writer_alive pid=$3"
            return 1
        fi
        echo "NAC_MEDIA_DB_EXPORT_QUIESCENT name=$2 pid=$3 walk_ok=1 sidecar=none"
    fi
    echo "NAC_MEDIA_DB_EXPORT_START name=$2 path=$1 writer_alive=$([ -n "${3:-}" ] && media_writer_alive "$3" && echo 1 || echo 0)"
    /bin/sh "$NAC_DIR/nac-media-db-export.sh" "$1" "$2"
    echo "NAC_MEDIA_DB_EXPORT_RC name=$2 rc=$?"
}


evict_one() {   # tile-to-keep    victim=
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

# W89 fix (ev-panel watcher): the shipped DriveApplication writes its
# panel-registration lines through DLT, so they land in the DLT catcher log
# (/tmp/nac-dlt-receive.log), NOT in the app's stdout redirect
# ($work/drive.log) the old watcher grepped. The shipped wording is also not
# uniform: Hybrid0110PanelID logs "NOT registered" while other panels log
# "is not registered", and W88 run B (evidence/w88-apps-drive-2026-12-18-slot7)
# showed the state flip inside one run ("NOT registered" at t+0s, then
# "is registered:" at t+60s when the config plane arrived). So: read the DLT
# catcher log first (stdout as fallback), match all three shipped wordings,
# let the LATEST marker line win, and emit a marker on every transition plus
# a FINAL summary instead of exiting on the first match (a first-match exit
# would have claimed ABSENT while the app later registered the panel).
# Diagnostic only: it never changes the app. $1=work dir $2=tile
# $3=window seconds $4=DLT catcher log path.
ev_panel_watch() {
    _epw_work=$1; _epw_tile=$2; _epw_max=${3:-120}
    _epw_dlt=${4:-/tmp/nac-dlt-receive.log}
    _epw_bb=${NAC_TILE_BUSYBOX:-/bin/busybox}
    _epw_i=0
    _epw_last=""
    while [ "$_epw_i" -lt "$_epw_max" ]; do
        _epw_line=$($_epw_bb grep -E 'Hybrid0110PanelID (is registered|NOT registered|is not registered)' \
            "$_epw_dlt" 2>/dev/null | $_epw_bb tail -1)
        if [ -z "$_epw_line" ]; then
            _epw_line=$($_epw_bb grep -E 'Hybrid0110PanelID (is registered|NOT registered|is not registered)' \
                "$_epw_work/$_epw_tile.log" 2>/dev/null | $_epw_bb tail -1)
        fi
        case "$_epw_line" in
            *"Hybrid0110PanelID is registered"*) _epw_state=present ;;
            *Hybrid0110PanelID*) _epw_state=absent ;;
            *) _epw_state="" ;;
        esac
        if [ -n "$_epw_state" ] && [ "$_epw_state" != "$_epw_last" ]; then
            if [ "$_epw_state" = present ]; then
                echo "NAC_TILE_EV_PANEL_PRESENT tile=$_epw_tile profile=ice"
            else
                echo "NAC_TILE_EV_PANEL_ABSENT tile=$_epw_tile profile=ice"
            fi
            _epw_last=$_epw_state
        fi
        if [ -s "$_epw_work/$_epw_tile.log" ] && ! kill -0 "$(cat "$_epw_work/$_epw_tile.pid" 2>/dev/null)" 2>/dev/null; then
            if [ -z "$_epw_last" ]; then
                echo "NAC_TILE_EV_PANEL_UNKNOWN tile=$_epw_tile reason=app_exited"
            else
                echo "NAC_TILE_EV_PANEL_FINAL tile=$_epw_tile profile=ice state=$_epw_last reason=app_exited"
            fi
            return 0
        fi
        _epw_i=$((_epw_i+1))
        sleep 1
    done
    if [ -z "$_epw_last" ]; then
        echo "NAC_TILE_EV_PANEL_UNKNOWN tile=$_epw_tile reason=no_marker_${_epw_max}s"
    else
        echo "NAC_TILE_EV_PANEL_FINAL tile=$_epw_tile profile=ice state=$_epw_last reason=window_${_epw_max}s"
    fi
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
    # The Media CAS fixture must be on disk BEFORE the app opens the DB, so it
    # is staged ahead of the provider/launch sequence, not inside it.
    case "$t" in
        media)
            if [ "${NAC_TILE_MMS_MODE:-off}" = jukebox ]; then
                start_live_jukebox || echo "NAC_MMS_JUKEBOX_FAILED"
            else
                stage_media_cas
                stage_media_jukebox
            fi
            ;;
    esac
    case "$t" in
        nav) start_nav_stack ;;
        phone)
            # A phone stack that did not arm is a measured fact, not a timeout:
            # report it at the dispatcher (RAM pid/exit logs cannot carry it)
            # and refuse the launch so no app frame is ever claimed for it.
            if ! start_phone_stack; then
                echo "NAC_TILE_APP_START_FAIL tile=phone reason=phone_provider_not_armed"
                cconsole "NAC_TILE_APP_START_FAIL tile=phone reason=phone_provider_not_armed"
                return 1
            fi
            ;;
        drive) start_cea_stack ;;
        media)
            # Stock-writer lane: index FIRST, then decide who answers the bus.
            # With NAC_TILE_MMS_INDEX=1 the shipped indexer writes the DB the
            # app reads, so a mock provider that invents ListDevices would
            # answer for a device the real writer produced. The provider is
            # therefore skipped unless the run explicitly asks for both
            # (NAC_TILE_MMS_MODE=mock + NAC_MMS_MOCK_WITH_INDEX=1) - and even
            # then the run logs which one owned the bus.
            if [ "${NAC_TILE_MMS_MODE:-off}" != jukebox ]; then
                start_media_indexer
            fi
            if [ "${NAC_TILE_MMS_MODE:-${NAC_MMS_MODE:-off}}" = mock ] && \
               [ "${NAC_TILE_MMS_INDEX:-0}" = 1 ] && \
               [ "${NAC_MMS_MOCK_WITH_INDEX:-0}" != 1 ]; then
                echo "NAC_MMS_PROVIDER_STANDDOWN reason=stock_writer_index mode=mock"
            else
                start_media_provider
            fi
            ;;
    esac
    qml=/usr/lib/qt5/qml/Wave1:/usr/lib/qt5/qml
    qtp=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework
    qtdbg=0; qmltrace=0; qtrules=; dbustrace=0
    [ "${NAC_TILE_QT_DEBUG:-0}" = 1 ] && qtdbg=1
    if [ "${NAC_TILE_QML_TRACE:-0}" = 1 ]; then
        qmltrace=1
        qtrules='qt.qml.*=true;qt.quick.*=true'
    fi
    [ "${NAC_TILE_DBUS_TRACE:-0}" = 1 ] && dbustrace=1
    case "$t" in
        settings) qtp=/usr/lib/ovip/AppFwk/Domains/HLS:$qtp ;;
        climate) qml=/usr/lib/qt5/qml/Wave2:/usr/lib/qt5/qml
                 qtp=$qtp:/usr/lib/qt5/plugins ;;
        drive) qml=/usr/lib/qt5/qml/Wave2:/usr/lib/qt5/qml
               qtp=$qtp:/usr/lib/qt5/plugins ;;
    esac
    count=0
    [ -f "$reg" ] && count=$(/bin/busybox wc -l < "$reg")
    if [ "$count" -ge "$MAX_APPS" ]; then evict_one "$t"; fi
    echo "$t" >> "$reg"
    preload=$NAC_DIR/libNacStreamBridge.so
    tour_trace=
    [ ! -f "$NAC_DIR/screen-tour-trace" ] || tour_trace=1
    [ -e "$NAC_DIR/libNacStrlenGuard.so" ] && preload="$NAC_DIR/libNacStrlenGuard.so:$preload"
    [ "${NAC_RT_CRASH_PRELOAD:-0}" = 1 ] && [ -e "$NAC_DIR/libNacCrash.so" ] &&
        preload="$NAC_DIR/libNacCrash.so:$preload"
    # Opt-in read-only OPEN OBSERVERS for the media data path
    # (notes/re/media-open-trigger-run-2026-12-07.md). Two independent
    # witnesses of the same event, so a libc call form the interposer misses
    # cannot turn a real open into a false "absent":
    #   libNacCasSeed   - interposes MMS_DB_open_database (0x37c32e58) and
    #                     prints NAC_CAS_SEED open_req=<path>  (accept line)
    #   libNacStatSpy   - libc-level open/openat on /var/lib/mms/*.db
    # Both observe and forward only. NAC_TILE_MEDIA_CAS=1 arms them for the
    # media tile; NAC_TILE_STAT_SPY=1 adds the stat spy to any tile. The
    # launcher always logs which preload actually happened, so an on-but-not-
    # packed switch is a measured fact rather than a silent no-op.
    cas_seed_db=
    if [ "$t" = media ] && [ "${NAC_TILE_MEDIA_CAS:-0}" = 1 ]; then
        cas_dir=${NAC_TILE_MEDIA_CAS_DIR:-/var/lib/mms}
        cas_dev=${NAC_TILE_MEDIA_CAS_DEVICE:-jukebox}
        cas_seed_db=$cas_dir/$cas_dev.db
        if [ -e "$NAC_DIR/libNacCasSeed.so" ]; then
            preload="$NAC_DIR/libNacCasSeed.so:$preload"
            echo "NAC_TILE_CAS_SEED tile=media preload=1 db=$cas_seed_db"
        else
            echo "NAC_TILE_CAS_SEED tile=media preload=0 db=$cas_seed_db missing=$NAC_DIR/libNacCasSeed.so"
        fi
    fi
    stat_spy_media=0
    if [ "${NAC_TILE_STAT_SPY:-0}" = 1 ] || [ "$t" = media ] && \
       [ "${NAC_TILE_MEDIA_CAS:-0}" = 1 ]; then
        if [ -e "$NAC_DIR/libNacStatSpy.so" ]; then
            preload="$NAC_DIR/libNacStatSpy.so:$preload"
            stat_spy_media=1
            echo "NAC_TILE_STAT_SPY_PRELOAD tile=$t path=$NAC_DIR/libNacStatSpy.so"
        else
            echo "NAC_TILE_STAT_SPY_MISSING tile=$t path=$NAC_DIR/libNacStatSpy.so"
        fi
    fi
    # The stock master shows an app only after HMIMaster::notifyAlive() matches
    # mRequestedAppId (the Last User Context app id). On a real car that string
    # comes from persistence, written when the HMI activates an app's main
    # screen (ClientBroker::sltMainScreenActive -> setMainScreenActive ->
    # writeLastUserContext). This emulator has no factory persistence, so the
    # opt-in NAC_TILE_LUC_SET_APP=1 reproduces exactly that stock broker call
    # *before* the app registers (so its own sltAlive matches and the master's
    # own startLUCApp -> sgnShowMainScreen path runs). Only the missing user
    # context data is supplied; the show itself is the shipped code.
    # apps-i/j/k (2026-11-28, lead's counts): the call only has an effect when
    # the master ALREADY owns org.ovip.uifwk when it is sent (apps-i: 2 landed
    # calls -> PASS; apps-j: 1, apps-k: 0 -> no stream). luc_context_arm()
    # waits for the name (bounded), sends the stock call with a reply wait and
    # retries until the broker answers ok BEFORE the app is launched; every
    # attempt's D-Bus return is logged. The app launch below is reachable only
    # after that bounded gate returns (armed or UNCONFIRMED).
    if luc_set_app_enabled; then
        nac_unit=$(tile_unit "$t")
        if [ -n "$nac_unit" ]; then
            if luc_context_arm "$t" "$nac_unit"; then
                echo "NAC_TILE_LUC_ARM tile=$t unit=$nac_unit state=armed"
                [ "$t" = climate ] && cconsole \
                    "NAC_TILE_LUC_ARM tile=$t unit=$nac_unit state=armed"
            else
                echo "NAC_TILE_LUC_ARM tile=$t unit=$nac_unit state=unconfirmed"
                [ "$t" = climate ] && cconsole \
                    "NAC_TILE_LUC_ARM tile=$t unit=$nac_unit state=unconfirmed"
                # apps-m11: launching without a saved requested-app id only
                # produces a notify_alive that never matches, i.e. a silent
                # no-show. Skip the launch unless explicitly allowed.
                if [ "${NAC_TILE_PRELAND_REQUIRE:-1}" = 1 ]; then
                    echo "NAC_TILE_APP_LAUNCH_SKIPPED tile=$t reason=preland_save_unconfirmed"
                    [ "$t" = climate ] && cconsole \
                        "NAC_TILE_APP_LAUNCH_SKIPPED tile=$t reason=preland_save_unconfirmed"
                    return 4
                fi
            fi
            sleep ${NAC_TILE_PRE_SETTLE_SECS:-2}
        else
            echo "NAC_TILE_LUC_SET_APP_SKIPPED tile=$t reason=no_unit"
        fi
    else
        echo "NAC_TILE_LUC_SET_APP_SKIPPED tile=$t reason=opt_in_off"
    fi
    (
        cd "${bin%/*}" 2>/dev/null || cd /
        # Climate: run the app inside its shipped unit's cgroup so
        # sd_pid_get_unit (used by PCL and the NSM) resolves
        # ovip-sys-veh-climate.service - the same unit whose RCT the boot
        # fixture writes. No reply is faked; the process really is in that
        # cgroup (see nac-fake-unit.sh).
        cli=
        cli_preload=
        if [ "$t" = climate ] && [ "${NAC_RT_FAKE_UNITS:-0}" = 1 ] && \
           [ -x /tmp/nac/nac-fake-unit.sh ]; then
            cli="/tmp/nac/nac-fake-unit.sh ovip-sys-veh-climate.service"
            # B17: nac-fake-unit.sh is a /bin/sh script and busybox sh has no
            # libpthread. The bridge starts its input thread in its constructor,
            # so putting it in the wrapper's LD_PRELOAD kills that shell with
            # "undefined symbol: pthread_create" (rc=127) before it execs the
            # app. Keep the wrapper shell clean; hand the same preload over for
            # its final exec (NAC_FAKE_UNIT_PRELOAD).
            cli_preload=$preload
            preload=
            echo "NAC_TILE_FAKE_UNIT tile=$t unit=ovip-sys-veh-climate.service preload_handoff=1"
        fi
        settings_tour=0
        if [ "$t" = settings ] && [ "$tour_trace" = 1 ] && [ "${NAC_RT_SETTINGS_TOUR:-0}" = 1 ]; then
            settings_tour=1
            # Match the B9 RCT unit and keep the preload out of busybox (B17).
            if [ "${NAC_RT_FAKE_UNITS:-0}" = 1 ] && [ -x /tmp/nac/nac-fake-unit.sh ]; then
                cli="/tmp/nac/nac-fake-unit.sh ovip-sys-hmi-settings.service"
                cli_preload=$preload
                preload=
                echo "NAC_TILE_FAKE_UNIT tile=$t unit=ovip-sys-hmi-settings.service preload_handoff=1"
            fi
        fi
        t_start=$(/bin/busybox date +%s)
        unit_preload_env=
        [ -n "$cli_preload" ] && unit_preload_env="NAC_FAKE_UNIT_PRELOAD=$cli_preload"
        /bin/busybox env -i \
            PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp XDG_CACHE_HOME=/tmp/nac-qtcache/apps/"$t" \
            QML2_IMPORT_PATH="$qml" \
            QT_PLUGIN_PATH="$qtp" \
            QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic \
            QT_DEBUG_PLUGINS="$qtdbg" \
            QML_IMPORT_TRACE="$qmltrace" \
            QT_LOGGING_RULES="$qtrules" \
            OVIP_UIFWK_WELCOME_ANIMATION=0 OVIP_UIFWK_DUMP_QML_TREE=1 \
            DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" DBUS_SESSION_BUS_ADDRESS="$NAC_BUS" \
            NAC_RT_DBUS_TRACE="$dbustrace" NAC_RT_STREAM=10.0.2.2:"$port" \
            NAC_STAT_SPY_MEDIA="$stat_spy_media" NAC_RT_CAS_SEED_DB="$cas_seed_db" \
            NAC_RT_W=${NAC_RT_W:-1920} NAC_RT_H=${NAC_RT_H:-720} \
            NAC_RT_SCREEN=all NAC_RT_SCREEN_DEBUG=0 NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
            NAC_RT_PEUGEOT_WELCOME=0 NAC_RT_CAROUSEL_TEST=0 NAC_RT_CAROUSEL_KEEP_OPEN=0 \
            NAC_RT_SUPPRESS_ONOFF=0 NAC_RT_TRACE_HMI="${tour_trace:-0}" NAC_RT_PAYLOAD_MENU=0 \
            NAC_RT_SCREEN_TOUR="$tour_trace" \
            NAC_RT_NAVIGATE=0 NAC_RT_WHDSHELL=0 NAC_RT_COMPOSE=0 \
            NAC_RT_STATUSBAR_SHOW=0 NAC_RT_WM_PLACE=0 \
            NAC_RT_PAYLOAD_RESTART=0 NAC_RT_EPOCH=0 \
            NAC_RT_HIT_PROBE="${NAC_RT_HIT_PROBE:-0}" NAC_RT_SETTINGS_TOUR="$settings_tour" \
            NAC_RT_MEDIA_TOUR="${NAC_RT_MEDIA_TOUR:-0}" \
            NAC_RT_APP_UNIT="$t" \
            LD_LIBRARY_PATH=/tmp/nac-mesa-client LIBGL_DRIVERS_PATH="$NAC_DIR/mesa/dri" \
            EGL_PLATFORM=x11 DISPLAY=:0 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe \
            LD_PRELOAD="$preload" \
            $unit_preload_env \
            $cli "$bin" -platform minimalegl >"$work/$t.log" 2>&1
        rc=$?
        # NAC_TILE_CONSOLE_TRACE=1 mirrors the launcher's markers (and the app
        # log tail) to /dev/console. run2 showed a start that ran but left no
        # trace: the whole launcher output lives in a redirected RAM log that
        # this lane never reads. Off by default so other lanes are unchanged.
        if [ "${NAC_TILE_CONSOLE_TRACE:-0}" = 1 ]; then
            echo "NAC_TILE_APP_EXIT_CT tile=$t rc=$rc" | tee -a /dev/console
            /bin/busybox tail -25 "$work/$t.log" 2>/dev/null | \
                /bin/busybox sed -e 's/^/NAC_TILE_APPLOG /' | tee -a /dev/console
        fi
        t_end=$(/bin/busybox date +%s)
        # A silent exit must explain itself: rc plus how long the process
        # lived, then the app's own first and last lines. This goes to its own
        # RAM file (read by a witness probe) because this subshell must NOT
        # keep the caller's stdout open: while it held the console pipe, the
        # interactive shell never returned from `start` and every queued
        # diagnostic was stuck behind it (run3).
        {
            echo "NAC_TILE_APP_EXIT tile=$t rc=$rc secs=$((t_end - ${t_start:-0}))"
            echo "NAC_TILE_APP_LOG_HEAD tile=$t"
            /bin/busybox head -20 "$work/$t.log" 2>/dev/null
            echo "NAC_TILE_APP_LOG_TAIL tile=$t"
            /bin/busybox tail -40 "$work/$t.log" 2>/dev/null
        } >>/tmp/nac-tile-exit.log 2>&1
        # One line straight to the serial console: this subshell's stdout is
        # /dev/null (so it cannot hold the caller's pipe), but other lanes
        # still need the exit code visible on the console.
        echo "NAC_TILE_APP_EXIT tile=$t rc=$rc secs=$((t_end - ${t_start:-0}))" \
            >>/dev/console 2>/dev/null
    # </dev/null: the launched app must not inherit the serial console's
    # stdin. When it did (apps-m6), the interactive shell's queued extra.cmd
    # diagnostics were echoed but consumed by the app, so the master/DLT dump
    # after the launch never ran.
    ) >/dev/null 2>&1 </dev/null &
    apppid=$!
    echo $apppid > "$work/$t.pid"
    echo "NAC_TILE_APP_LAUNCH tile=$t pid=$apppid port=$port bin=$bin"
    # W88 Apps/Drive honesty marker: the shipped InternetApplication and
    # DriveApplication log through DLT. When the /tmp/dlt FIFO is absent the
    # client library buffers and DISCARDS the app's own diagnostic lines
    # ("FIFO /tmp/dlt cannot be opened. Retrying later..." then "Buffer full!
    # Messages will be discarded"; evidence/internet-app-dbus-2026-12-10-slot4
    # app-logs/apps.log lost 4767 messages, evidence/astra-ice-drive-2026-12-12-
    # slot2 app-logs/drive.log lost 3271). A run that never captured them must
    # say so instead of letting silence read as a negative. Marker only:
    # nothing is started, stopped or reconfigured here.
    case "$t" in
    apps|drive)
        if [ -p /tmp/dlt ]; then dlt_fifo=1; else dlt_fifo=0; fi
        if /bin/busybox pidof dlt-daemon >/dev/null 2>&1; then
            dlt_daemon=1
        else
            dlt_daemon=0
        fi
        echo "NAC_TILE_APP_DLT_SINK tile=$t fifo=$dlt_fifo daemon=$dlt_daemon"
        [ "$dlt_fifo" = 1 ] || \
            echo "NAC_TILE_APP_DLT_LOST tile=$t reason=no_dlt_fifo app_internal_logs_may_be_discarded=1"
        ;;
    esac
    [ "$t" = climate ] && cconsole \
        "NAC_TILE_APP_LAUNCH tile=$t pid=$apppid port=$port bin=$bin"
    # Climate: sample the process state until it goes, so a fast exit shows
    # WHEN it happened (the witness reads the file with a probe).
    if [ "$t" = climate ]; then
        (
            i=0
            while [ "$i" -lt 20 ]; do
                i=$((i+1)); sleep 10
                if [ -r "/proc/$apppid/status" ]; then
                    st=$(/bin/busybox grep -m1 '^State:' "/proc/$apppid/status")
                    echo "NAC_TILE_APP_WATCH tile=$t t=$((i*10))s ${st:-state_unknown}"
                else
                    echo "NAC_TILE_APP_GONE tile=$t after=$((i*10))s"
                    break
                fi
            done
        ) >/tmp/nac-tile-app-watch.log 2>&1 &
    fi
    # ICE gate assertion (owner's car is not an EV): the shipped Drive app
    # registers its hybrid panels only when the vehicle-data/telecoding plane
    # says hybrid present. With NAC_RT_EV_ENABLED=0 that plane stays non-EV;
    # this bounded watcher proves what the shipped app actually registered
    # (real app log, no QML patching). Diagnostic only: it never changes the
    # app. W89: delegated to ev_panel_watch (DLT catcher log + shipped wording
    # variants + latest-line-wins transitions; see the function comment).
    if [ "$t" = drive ] && [ "${NAC_RT_EV_ENABLED:-1}" = "0" ]; then
        ev_panel_watch "$work" "$t" "${NAC_TILE_EV_PANEL_WINDOW:-120}" /tmp/nac-dlt-receive.log &
    fi
}

owner_or_fail() {   # tile bus
    owner_or_fail_rc=0
    launch_pid=$(/bin/busybox cat "$work/$1.pid" 2>/dev/null)
    wait_owner "$2" "$WAIT_SECS" "$(field "$1" bin)" "$launch_pid" \
        || owner_or_fail_rc=$?
    if [ "$owner_or_fail_rc" = 0 ]; then return 0; fi
    if [ "$owner_or_fail_rc" = 2 ]; then
        echo "NAC_TILE_APP_DIED tile=$1 bus=$2"
        [ "$1" = climate ] && cconsole "NAC_TILE_APP_DIED tile=$1 bus=$2"
    elif [ "$owner_or_fail_rc" = 3 ]; then
        # The binary is running and has not taken its service name yet: report
        # WHERE it is, so the next observation is not "it timed out" again.
        echo "NAC_TILE_APP_NO_OWNER tile=$1 bus=$2 wait=${WAIT_SECS}s alive=1"
        [ "$1" = climate ] && cconsole \
            "NAC_TILE_APP_NO_OWNER tile=$1 bus=$2 wait=${WAIT_SECS}s alive=1"
        echo "NAC_TILE_APP_REPORT tile=$1"
        echo "--- watch"
        /bin/busybox tail -6 /tmp/nac-tile-app-watch.log 2>/dev/null
        echo "--- applog"
        /bin/busybox tail -40 "$work/$1.log" 2>/dev/null
        echo "--- exit"
        /bin/busybox tail -3 /tmp/nac-tile-exit.log 2>/dev/null
        echo "--- names"
        dbus-send --system --print-reply --reply-timeout=2000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.ListNames 2>/dev/null |
            /bin/busybox grep -aiE "climate|continental|ovip.hmi"
        echo "NAC_TILE_APP_REPORT_END tile=$1"
    else
        echo "NAC_TILE_APP_TIMEOUT tile=$1 bus=$2"
        [ "$1" = climate ] && cconsole "NAC_TILE_APP_TIMEOUT tile=$1 bus=$2"
        echo "NAC_TILE_APP_REPORT tile=$1 reason=unattributed"
        echo "--- watch"
        /bin/busybox tail -6 /tmp/nac-tile-app-watch.log 2>/dev/null
        echo "--- applog"
        /bin/busybox tail -40 "$work/$1.log" 2>/dev/null
        echo "NAC_TILE_APP_REPORT_END tile=$1"
    fi
    return 1
}

show_one() {   # tile
    t=$1
    case "$t" in
    media)
        owner_or_fail media $NB.MediaHMI || return 1
        broker $NB.MediaHMI MediaApp
        show_domain media $NB.MediaHMI /com/ovip/interHMI/Communication/MediaHMI \
            $NB.MediaHMI.sltOpenMediaScreen
        ;;
    settings)
        owner_or_fail settings $NB.SettingsHMI || return 1
        broker $NB.SettingsHMI SettingsApp
        show_domain settings $NB.SettingsHMI /com/ovip/interHMI/Communication/SettingsHMI \
            $NB.SettingsHMI.sltRequestShowSettingsPrimaryPanel
        ;;
    drive)
        owner_or_fail drive com.ovip.hmi.DriveService || return 1
        broker com.ovip.hmi.DriveService DriveApp
        # Wave 4 HMITransitionHandler::sltShowDriveScreen jump table
        # (0x37caf584): 0 requests Hybrid0110, 1 requests Drive3515 (OBC).
        drive_purpose=0
        if [ "${NAC_RT_DRIVE_OBC:-0}" = 1 ] && [ "${NAC_RT_VEHICLE_KIND:-}" = ice ]; then
            drive_purpose=1
        fi
        echo "NAC_TILE_DRIVE_REQUEST purpose=$drive_purpose"
        show_domain drive com.ovip.hmi.DriveService /ODriveHMIService \
            com.ovip.hmi.DriveHMIService.sltShowDriveScreen "int32:$drive_purpose"
        ;;
    phone)
        if owner_or_fail phone com.ovip.hmi.PhoneService; then
            broker com.ovip.hmi.PhoneService PhoneApplication
            show_domain phone com.ovip.hmi.PhoneService /OPhoneHMIService \
                com.ovip.hmi.PhoneHMIService.sltShowPhoneScreen int32:0
        else
            return 1
        fi
        ;;
    apps)
        if owner_or_fail apps com.ovip.hmi.internet.InternetDataService; then
            broker com.ovip.hmi.internet.InternetDataService InternetApplication
            # The shipped Internet lib exports no show method (verified).
            show_master_or_reclick apps
        else
            return 1
        fi
        ;;
    climate)
        # ClimateApp is a LastContextStart app: its HMI is created from
        # CClimateAppLogicMain::onStartApplication(), which the stock master
        # runs only when its Last User Context app id matches this unit
        # (HMIMaster::notifyAlive -> mRequestedAppId.indexOf(unit) ->
        # startLUCApp -> sgnShowMainScreen, notes/RE-LUC-CHAIN-2026-11-26.md).
        # The service registration itself happens in main() at process startup
        # (ClimateHMIServiceStub::createAdaptor), so wait on that real bus name,
        # com.ovip.hmi.ClimateService - NOT the interface/alias name.
        # Proof and the ownership guards: notes/re/climate-service-ownership-
        # 2026-12-06.md. This branch waits on the domain, then falls back to
        # driving the stock broker when the context did not match.
        climate_wait=$WAIT_SECS
        WAIT_SECS=${NAC_TILE_CLIMATE_WAIT_SECS:-150}
        if ! owner_or_fail climate "$CLIMATE_SERVICE"; then
            echo "NAC_TILE_CLIMATE_LUC_FALLBACK tile=climate bus=$CLIMATE_SERVICE"
            show_master_or_reclick climate
            if [ -e "$NAC_DIR/luc-show-enabled" ] && \
               [ -f "$NAC_DIR/services.d/96-luc-seed.sh" ]; then
                NAC_RT_SEED_LUC=1 \
                NAC_RT_SEED_LUC_UNIT=luc@ovip-sys-veh-climate.service \
                    sh "$NAC_DIR/services.d/96-luc-seed.sh" \
                    >"${NAC_TILE_CLIMATE_RESEED_LOG:-/tmp/nac-luc-climate.log}" 2>&1
                echo "NAC_TILE_LUC_RESEED tile=climate unit=luc@ovip-sys-veh-climate.service"
            fi
            # Re-fire the stock user-switch source (AFW ProfileManagement mock)
            # now that the LUC context points at the climate unit.
            if [ -e "$NAC_DIR/libNacProfileMock.so" ]; then
                old_pm=$(cat /tmp/nac-profile-mock.pid 2>/dev/null)
                [ -n "$old_pm" ] && kill "$old_pm" 2>/dev/null
                sleep 1
                DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" \
                    LD_PRELOAD="$NAC_DIR/libNacProfileMock.so" \
                    /bin/busybox sleep 300 >/tmp/nac-profile-mock.log 2>&1 &
                echo $! >/tmp/nac-profile-mock.pid
                echo "NAC_TILE_PROFILE_RESWITCH tile=climate pid=$!"
            fi
            WAIT_SECS=${NAC_TILE_CLIMATE_WAIT_SECS:-150}
            if ! owner_or_fail climate "$CLIMATE_SERVICE"; then
                WAIT_SECS=$climate_wait
                climate_report
                return 1
            fi
        fi
        WAIT_SECS=$climate_wait
        climate_report
        # Stock entry point of the AC screen (adaptor XML in
        # libClimateHMIServiceAdaptor.so): purpose 0 = normal/open. The
        # destination is the owned name (com.ovip.hmi.ClimateService); the
        # method/interface stays com.ovip.hmi.ClimateHMIService, exactly like
        # the shipped libClimateHMIServiceBrokerLib.so client.
        show_domain climate "$CLIMATE_SERVICE" "$CLIMATE_PATH" \
            "$CLIMATE_ALIAS.sltShowClimateScreen" int32:0
        /bin/busybox sleep 5
        climate_report
        ;;
    nav)
        if owner_or_fail nav com.ovip.NavigationApplicationService.INavigation; then
            broker com.ovip.NavigationApplicationService.INavigation NavigationApp
            # INavigation has no show method (verified); needs master requestShow.
            show_master_or_reclick nav
        else
            return 1
        fi
        ;;
    esac
    echo "NAC_TILE_APP_SHOW_SENT tile=$t"
}

# Offline test hook: source the file (`. nac-tile-apps.sh`) with
# NAC_TILE_LIB_ONLY=1 to load the functions without running a dispatch. In the
# guest this variable is never set, so the dispatcher below always runs.
if [ "${NAC_TILE_LIB_ONLY:-0}" = 1 ]; then
    return 0 2>/dev/null || exit 0
fi

case "$1" in
diag)
    app_diag "$2"
    ;;
start|show)
    t=$2
    [ -n "$t" ] || { echo "NAC_TILE_APP_USAGE"; exit 2; }
    [ -n "$(field "$t" bin)" ] || { echo "NAC_TILE_APP_UNKNOWN tile=$t"; exit 2; }
    # Climate 2026-12-06 (run8): the launcher's stdout is a RAM file, so a start
    # that dies between the dispatcher and the first echoed gate leaves NO
    # trace anywhere the host can read. This first line goes to the console
    # before any gate, so "did the launcher run at all" is always answerable.
    [ "$t" = climate ] && cconsole "NAC_TILE_START_BEGIN tile=$t mode=$1"
    if [ "$1" = "start" ]; then
        # One starter at a time; the lock is RAM-only. The app itself outlives
        # this subshell (orphaned), which is intended.
        (
            if ! mkdir "$work/.lock" 2>/dev/null; then
                echo "NAC_TILE_APP_BUSY tile=$t" | tee -a /dev/console
                exit 3
            fi
            trap 'rmdir "$work/.lock" 2>/dev/null' EXIT INT TERM
            start_one "$t"
        )
        start_rc=$?
        echo "NAC_TILE_START_RC tile=$t rc=$start_rc" | tee -a /dev/console
        # A second `start` that lost the lock must not fall through to
        # show_one: the first starter may still be waiting for its stack (nav
        # waits up to NAC_RT_NAV_WAIT_SECS for MapMatchedPosition), so the app
        # binary is not launched yet and owner_or_fail would report a false
        # NAC_TILE_APP_DIED. The first command owns the show.
        [ "$start_rc" = 3 ] && exit 0
        # 4 = the pre-launch save gate refused (bounded): do not wait for a bus
        # name the app was never launched to own.
        [ "$start_rc" = 4 ] && exit 0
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
    echo "NAC_TILE_APP_USAGE: $0 start|show|kill|stopall|list|diag <tile|all>"
    exit 2
    ;;
esac
