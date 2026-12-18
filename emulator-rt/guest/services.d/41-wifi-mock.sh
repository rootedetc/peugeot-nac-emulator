# 41-wifi-mock.sh - opt-in typed owner for com.contiautomotive.WIFI.MgrService.
#
# WHY
#   The Internet tile's WiFi layer (InternetApplication -> libAfwWifiFramework-
#   Service.so) reads its presence/state from this system-bus name. On the car
#   /usr/sbin/wifimgr owns it; in QEMU wifimgr needs the CSR/unifi1 hardware and
#   never owns it, so the app stays at "wifi unavailable" and the primary panel
#   never gets its content. See notes/re/internet-features-u1-2026-12-07.md (U1)
#   and notes/re/wifi-mgrservice-contract-2026-12-07.md (the wire contract).
#
# WHAT
#   Preloads /tmp/nac/libNacWifiMock.so into a sacrificial `busybox sleep`; the
#   constructor owns the shipped bus triple and answers with the typed replies
#   the client decodes. It never draws: every pixel still comes from the shipped
#   InternetApplication.
#
# OFF BY DEFAULT (NAC_WIFI_MOCK=1 enables). When something REAL already owns the
# name - wifimgr started by NAC_MOCK_NET_WIFI_REAL=1, or a stale stub from
# 40-nav-internet.sh - this hook stands the stub down first, because the old
# prebuilt services.d copy answered every call with an EMPTY reply and would
# otherwise keep the name and mask the typed one.
#
# Env:
#   NAC_WIFI_MOCK=1            enable (default 0)
#   NAC_WIFI_MOCK_WAIT=10      seconds to wait for the name to appear
#   NAC_WIFI_MOCK_VERBOSE=1    per-reply dict-key log lines
#   NAC_WIFI_MOCK_PUSH=1       push one Status(CLIENT_RDY) shortly after start
#   NAC_WIFI_MOCK_REOWN=1       after the Internet app owns its export name,
#                               kill + relaunch the mock once so the bus sees a
#                               NameOwnerChanged transition (W89: the shipped
#                               Qt 5.5 QDBusServiceWatcher only reacts to
#                               transitions, never to an already-owned name)
#   NAC_WIFI_MOCK_REOWN_WAIT=600  cap seconds to wait for the app name
#   NAC_WIFI_MOCK_*_CODE=...   event-code knobs (see nac_wifi_mock.c)
#
# Markers (also on the console through the worker log tail, and on the guest
# console directly because the constructor's stderr is the log file):
#   NAC_WIFI_MOCK_HOOK_SOURCED=1
#   NAC_WIFI_MOCK_HOOK=skipped|launch|already|fail|no_binary|no_bus
#   NAC_WIFI_MOCK_HOOK_NAME_OWNED=1|0
#   NAC_WIFI_MOCK_HOOK_LOG=<path>
# and inside the log, from the mock itself:
#   NAC_WIFI_MOCK_NAME_OWNED / _CALL / _REPLY / _SIGNAL / _UNHANDLED
#
# The loader contract is "return promptly": the wait loop and the log tail run
# in background subshells at the bottom, the sourced body only forks.
NAC_WIFI_MOCK=${NAC_WIFI_MOCK:-0}
NAC_WIFI_MOCK_WAIT=${NAC_WIFI_MOCK_WAIT:-10}
NAC_WIFI_MOCK_SO=${NAC_WIFI_MOCK_SO:-/tmp/nac/libNacWifiMock.so}
NAC_WIFI_MOCK_LOG=${NAC_WIFI_MOCK_LOG:-/tmp/nac-wifi-mock.log}
NAC_WIFI_MOCK_PIDFILE=${NAC_WIFI_MOCK_PIDFILE:-/tmp/nac-wifi-mock.pid}
NAC_WIFI_MOCK_REOWN=${NAC_WIFI_MOCK_REOWN:-0}
NAC_WIFI_MOCK_REOWN_WAIT=${NAC_WIFI_MOCK_REOWN_WAIT:-600}
NAC_WIFI_MOCK_REOWN_POLL=${NAC_WIFI_MOCK_REOWN_POLL:-5}
NAC_WIFI_MOCK_REOWN_SETTLE=${NAC_WIFI_MOCK_REOWN_SETTLE:-2}
NAC_WIFI_MOCK_BUSYBOX=${NAC_WIFI_MOCK_BUSYBOX:-/bin/busybox}
# Name the Internet app exports when its HMI core is up (W88 run A proved the
# app registers it over the system bus); the re-own waits for this so the
# app's CWifiManagerService watcher already exists when the transition fires.
NAC_WIFI_MOCK_REOWN_APP_NAME=${NAC_WIFI_MOCK_REOWN_APP_NAME:-com.ovip.hmi.internet.InternetDataService}

echo "NAC_WIFI_MOCK_HOOK_SOURCED=1"

if [ "$NAC_WIFI_MOCK" != "1" ]; then
    echo "NAC_WIFI_MOCK_HOOK=skipped reason=knob_off"
    return 0
fi

if [ ! -e "$NAC_WIFI_MOCK_SO" ]; then
    # The .so is built by tools/prepare_rt.py (build_wifi_mock) and packed at
    # /tmp/nac/libNacWifiMock.so. A missing file is a packaging problem, not a
    # silent no-op: say so, and let the app stay at its unavailable defaults.
    echo "NAC_WIFI_MOCK_HOOK=no_binary path=$NAC_WIFI_MOCK_SO"
    return 0
fi

nac_wifi_mock_owned() {
    "$nac_dbussend" --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner string:com.contiautomotive.WIFI.MgrService \
        2>/dev/null | grep -q 'boolean true'
}

nac_wifi_name_owned() {
    "$nac_dbussend" --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner string:"$1" \
        2>/dev/null | grep -q 'boolean true'
}

# Launch (or relaunch) the typed mock: constructor requests the name, then
# loops. The log file is where the mock's NAC_WIFI_MOCK_* markers land.
nac_wifi_mock_launch() {
    (
        DBUS_SYSTEM_BUS_ADDRESS="${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}" \
        NAC_WIFI_MOCK=1 \
        LD_PRELOAD=$NAC_WIFI_MOCK_SO \
            $NAC_WIFI_MOCK_BUSYBOX sleep 86400 >>"$NAC_WIFI_MOCK_LOG" 2>&1 &
        echo $! >"$NAC_WIFI_MOCK_PIDFILE"
    ) </dev/null
}

# Prefer the guest's dbus-send; fall back to the busybox applet if the image
# only ships that one.
nac_dbussend=${nac_dbussend:-}
if [ -z "$nac_dbussend" ]; then
    if [ -x /usr/bin/dbus-send ]; then
        nac_dbussend=/usr/bin/dbus-send
    elif [ -x /bin/dbus-send ]; then
        nac_dbussend=/bin/dbus-send
    else
        nac_dbussend=/bin/busybox
    fi
fi

# 1) Stand down a STALE stub: 40-nav-internet.sh preloads
#    services.d/libNacWifiMock.so (the pre-typed build that answered every call
#    with an empty method_return). If that process still holds the name, no
#    typed reply can ever reach the app, so it is stopped and the name is
#    released. Only ever our own stub: the pid file is the stub's own.
if [ -f "$NAC_WIFI_MOCK_PIDFILE" ]; then
    old=$(cat "$NAC_WIFI_MOCK_PIDFILE" 2>/dev/null)
    if [ -n "$old" ] && kill -0 "$old" 2>/dev/null; then
        case "$(readlink "/proc/$old/exe" 2>/dev/null)" in
            */busybox|*/busybox.nosuid|busybox)
                kill "$old" 2>/dev/null && \
                    echo "NAC_WIFI_MOCK_HOOK=stale_stub_stopped pid=$old" ;;
            *)
                echo "NAC_WIFI_MOCK_HOOK=stale_pid_reused pid=$old (left alone)" ;;
        esac
        sleep 1
    fi
    rm -f "$NAC_WIFI_MOCK_PIDFILE"
fi

# 2) Never shadow a REAL owner (wifimgr, or anything else already there).
if nac_wifi_mock_owned; then
    echo "NAC_WIFI_MOCK_HOOK=already (a real owner holds the name; standing down)"
    echo "NAC_WIFI_MOCK_HOOK_NAME_OWNED=1"
    return 0
fi

# 3) Launch the typed mock (factored so the re-own path can relaunch it).
nac_wifi_mock_launch
echo "NAC_WIFI_MOCK_HOOK=launch so=$NAC_WIFI_MOCK_SO log=$NAC_WIFI_MOCK_LOG"
echo "NAC_WIFI_MOCK_HOOK_LOG=$NAC_WIFI_MOCK_LOG"

# 4) Confirm in the background (the sourced body must not wait). The console
#    mirror prints the mock's own markers so a witness can grep the console.
(
    n=0
    while [ "$n" -lt "$NAC_WIFI_MOCK_WAIT" ]; do
        if nac_wifi_mock_owned; then
            echo "NAC_WIFI_MOCK_HOOK_NAME_OWNED=1 wait=${n}s"
            break
        fi
        n=$((n + 1))
        sleep 1
    done
    if [ "$n" -ge "$NAC_WIFI_MOCK_WAIT" ]; then
        echo "NAC_WIFI_MOCK_HOOK=fail reason=name_not_owned after=${NAC_WIFI_MOCK_WAIT}s"
        echo "NAC_WIFI_MOCK_HOOK_NAME_OWNED=0"
    fi
) </dev/null &

# 5) Mirror the mock's markers onto the console (tail -n +1 also prints lines
#    written before tail started, so the NAME_OWNED line is never lost).
(
    trap '' HUP
    tail -n +1 -f "$NAC_WIFI_MOCK_LOG" 2>/dev/null
) </dev/null &

# 6) Opt-in RE-OWN transition (NAC_WIFI_MOCK_REOWN=1). W89 static finding:
#    the shipped Qt 5.5.0 QDBusServiceWatcher (libQt5DBus.so.5.5.0,
#    QDBusConnectionPrivate::watchService) only connectSignal()s a
#    NameOwnerChanged match - it never queries the current owner, so a name
#    owned BEFORE the app's CWifiManagerService ctor ran never produces
#    serviceRegistered, sltServiceRegistered never runs, and the app never
#    issues GetStatus (W88 run A: mock owned the name from boot, 0 calls).
#    On the car wifimgr starts after the HMI, so the transition exists there.
#    Here we create the transition honestly: wait until the Internet app owns
#    its export name (HMI core up, watcher installed), then kill + relaunch
#    the mock once. Markers: NAC_WIFI_MOCK_REOWN=waiting|kill|relaunch|done|
#    timeout|no_pid.
if [ "$NAC_WIFI_MOCK_REOWN" = "1" ]; then
    (
        n=0
        while [ "$n" -lt "$NAC_WIFI_MOCK_REOWN_WAIT" ]; do
            if nac_wifi_name_owned "$NAC_WIFI_MOCK_REOWN_APP_NAME"; then
                break
            fi
            n=$((n + NAC_WIFI_MOCK_REOWN_POLL))
            sleep "$NAC_WIFI_MOCK_REOWN_POLL"
        done
        if [ "$n" -ge "$NAC_WIFI_MOCK_REOWN_WAIT" ]; then
            echo "NAC_WIFI_MOCK_REOWN=timeout app=$NAC_WIFI_MOCK_REOWN_APP_NAME after=${n}s"
            exit 0
        fi
        echo "NAC_WIFI_MOCK_REOWN=waiting app_owned_after=${n}s"
        pid=$(cat "$NAC_WIFI_MOCK_PIDFILE" 2>/dev/null)
        if [ -z "$pid" ] || ! kill -0 "$pid" 2>/dev/null; then
            echo "NAC_WIFI_MOCK_REOWN=no_pid pidfile=$NAC_WIFI_MOCK_PIDFILE"
            exit 0
        fi
        kill "$pid" 2>/dev/null && echo "NAC_WIFI_MOCK_REOWN=kill pid=$pid"
        sleep "$NAC_WIFI_MOCK_REOWN_SETTLE"
        nac_wifi_mock_launch
        echo "NAC_WIFI_MOCK_REOWN=relaunch pid=$(cat "$NAC_WIFI_MOCK_PIDFILE" 2>/dev/null)"
        echo "NAC_WIFI_MOCK_REOWN=done"
    ) </dev/null &
fi

echo "NAC_WIFI_MOCK_HOOK_RETURN=1"
return 0
