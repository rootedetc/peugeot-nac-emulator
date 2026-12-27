#!/bin/sh
# nac-wifi-mock.sh --- launch the typed WIFI.MgrService D-Bus provider and
# perform the single owner transition the shipped Qt 5.5 watcher needs.
#
# Started by nac-mock-wifi.service. Preloads /tmp/nac/libNacWifiMock.so into a
# sacrificial `busybox sleep`; the mock constructor owns
# com.contiautomotive.WIFI.MgrService and answers the client-decoded replies.
#
# W89 static finding (libQt5DBus 5.5.0): QDBusConnectionPrivate::watchService
# only connects NameOwnerChanged; a name already owned before the Internet
# app's CWifiManagerService ctor is never announced. The wrapper therefore
# waits until the Internet app owns its own export name (HMI core up, watcher
# installed), then kills and relaunches the mock once so the shipped app sees
# a real NameOwnerChanged transition. The transition is opt-out with
# NAC_WIFI_MOCK_REOWN=0 for a control run.
#
# Env (all optional):
#   NAC_WIFI_MOCK_SO        /tmp/nac/libNacWifiMock.so
#   NAC_WIFI_MOCK_BUSYBOX   /bin/busybox
#   NAC_WIFI_MOCK_DBUSSEND  /usr/bin/dbus-send
#   NAC_WIFI_MOCK_WAIT      60
#   NAC_WIFI_MOCK_REOWN     1
#   NAC_WIFI_MOCK_REOWN_APP_NAME com.ovip.hmi.internet.InternetDataService
#   NAC_WIFI_MOCK_REOWN_SETTLE 3
set -u

WIFI_NAME=com.contiautomotive.WIFI.MgrService
SO=${NAC_WIFI_MOCK_SO:-/tmp/nac/libNacWifiMock.so}
BUSYBOX=${NAC_WIFI_MOCK_BUSYBOX:-/bin/busybox}
DBUSSEND=${NAC_WIFI_MOCK_DBUSSEND:-/usr/bin/dbus-send}
WAIT=${NAC_WIFI_MOCK_WAIT:-60}
REOWN=${NAC_WIFI_MOCK_REOWN:-1}
APP=${NAC_WIFI_MOCK_REOWN_APP_NAME:-com.ovip.hmi.internet.InternetDataService}
SETTLE=${NAC_WIFI_MOCK_REOWN_SETTLE:-3}
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}

owned() {
    "$DBUSSEND" --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null |
        grep -q 'boolean true'
}

MOCK_PID=

start_mock() {
    NAC_WIFI_MOCK=1 LD_PRELOAD="$SO" "$BUSYBOX" sleep 86400 &
    MOCK_PID=$!
    echo "NAC_MOCK_WIFI_START pid=$MOCK_PID so=$SO"
    n=0
    while [ "$n" -lt "$WAIT" ]; do
        if owned "$WIFI_NAME"; then
            echo "NAC_MOCK_WIFI_READY name=$WIFI_NAME pid=$MOCK_PID wait=${n}s"
            return 0
        fi
        if ! kill -0 "$MOCK_PID" 2>/dev/null; then
            wait "$MOCK_PID" 2>/dev/null
            echo "NAC_MOCK_WIFI=exited pid=$MOCK_PID rc=$?"
            return 1
        fi
        n=$((n + 1))
        sleep 1
    done
    echo "NAC_MOCK_WIFI=name_timeout name=$WIFI_NAME wait=${WAIT}s"
    return 1
}

if [ ! -e "$SO" ]; then
    echo "NAC_MOCK_WIFI=no_binary path=$SO"
    exit 0
fi
if owned "$WIFI_NAME"; then
    echo "NAC_MOCK_WIFI=already_owned name=$WIFI_NAME"
    exit 0
fi

start_mock || exit 1

if [ "$REOWN" = 1 ]; then
    n=0
    app_owned=0
    while [ "$n" -lt "$WAIT" ]; do
        if owned "$APP"; then
            app_owned=1
            echo "NAC_MOCK_WIFI_REOWN=app_owned app=$APP wait=${n}s"
            break
        fi
        if ! kill -0 "$MOCK_PID" 2>/dev/null; then
            break
        fi
        n=$((n + 1))
        sleep 1
    done
    if [ "$app_owned" = 1 ]; then
        sleep "$SETTLE"
        echo "NAC_MOCK_WIFI_REOWN=kill pid=$MOCK_PID settle=${SETTLE}s"
        kill "$MOCK_PID" 2>/dev/null
        i=0
        while kill -0 "$MOCK_PID" 2>/dev/null && [ "$i" -lt 10 ]; do
            i=$((i + 1))
            sleep 1
        done
        kill -9 "$MOCK_PID" 2>/dev/null || true
        sleep 1
        echo "NAC_MOCK_WIFI_REOWN=relaunch"
        start_mock || exit 1
        echo "NAC_MOCK_WIFI_REOWN=done"
    else
        echo "NAC_MOCK_WIFI_REOWN=timeout app=$APP wait=${n}s"
    fi
fi

wait "$MOCK_PID"
