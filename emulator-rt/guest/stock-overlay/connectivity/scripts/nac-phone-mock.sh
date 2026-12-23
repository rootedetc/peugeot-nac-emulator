#!/bin/sh
# nac-phone-mock.sh --- launch the PhonePlugin_BT data-only D-Bus provider.
#
# Started by nac-mock-phone.service. Preloads /tmp/nac/libNacPhoneMock.so into
# a sacrificial `busybox sleep`; the mock constructor owns
# com.contiautomotive.PhonePlugin_BT and answers the shipped plugin contract.
# This wrapper only verifies the name appeared and then keeps the unit alive
# until the child is stopped. It never draws and never edits a shipped file.
#
# Env (all optional; unit defaults shown):
#   NAC_PHONE_MOCK_SO       /tmp/nac/libNacPhoneMock.so
#   NAC_PHONE_MOCK_BUSYBOX  /bin/busybox
#   NAC_PHONE_MOCK_DBUSSEND /usr/bin/dbus-send
#   NAC_PHONE_MOCK_WAIT     60
#   NAC_PHONE_MOCK_MODE     paired|no-phone
set -u

BUS_NAME=com.contiautomotive.PhonePlugin_BT
SO=${NAC_PHONE_MOCK_SO:-/tmp/nac/libNacPhoneMock.so}
BUSYBOX=${NAC_PHONE_MOCK_BUSYBOX:-/bin/busybox}
DBUSSEND=${NAC_PHONE_MOCK_DBUSSEND:-/usr/bin/dbus-send}
WAIT=${NAC_PHONE_MOCK_WAIT:-60}
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}

owned() {
    "$DBUSSEND" --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null |
        grep -q 'boolean true'
}

if [ ! -e "$SO" ]; then
    echo "NAC_MOCK_PHONE=no_binary path=$SO"
    exit 0
fi
if owned "$BUS_NAME"; then
    echo "NAC_MOCK_PHONE=already_owned name=$BUS_NAME"
    exit 0
fi

echo "NAC_MOCK_PHONE_START mode=${NAC_PHONE_MOCK_MODE:-paired} so=$SO"
LD_PRELOAD="$SO" "$BUSYBOX" sleep 86400 &
pid=$!
n=0
ready=0
while [ "$n" -lt "$WAIT" ]; do
    if owned "$BUS_NAME"; then
        echo "NAC_MOCK_PHONE_READY name=$BUS_NAME pid=$pid wait=${n}s"
        ready=1
        break
    fi
    if ! kill -0 "$pid" 2>/dev/null; then
        wait "$pid" 2>/dev/null
        echo "NAC_MOCK_PHONE=exited pid=$pid rc=$?"
        exit 1
    fi
    n=$((n + 1))
    sleep 1
done
if [ "$ready" != 1 ]; then
    echo "NAC_MOCK_PHONE=name_timeout name=$BUS_NAME wait=${WAIT}s"
fi
wait "$pid"
