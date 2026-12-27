#!/bin/sh
# Bounded ExecStartPre for the shipped TelephonyService and Internet app.
# Report a missing provider and let the stock client's retry path run.
set -u
BUS_NAME=${1:-com.contiautomotive.PhonePlugin_BT}
WAIT=${NAC_CONNECTIVITY_PROVIDER_WAIT:-60}
DBUSSEND=${NAC_CONNECTIVITY_PROVIDER_DBUSSEND:-/usr/bin/dbus-send}
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}

owned() {
    "$DBUSSEND" --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null |
        grep -q 'boolean true'
}

n=0
while [ "$n" -lt "$WAIT" ]; do
    if owned "$BUS_NAME"; then
        echo "NAC_CONNECTIVITY_PROVIDER_WAIT owner=1 name=$BUS_NAME wait=${n}s"
        exit 0
    fi
    n=$((n + 1))
    sleep 1
done
echo "NAC_CONNECTIVITY_PROVIDER_WAIT owner=0 name=$BUS_NAME wait=${WAIT}s"
exit 0
