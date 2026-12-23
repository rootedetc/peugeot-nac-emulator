#!/bin/sh
# wait-phone-plugin.sh --- bounded ExecStartPre for the shipped TelephonyService.
#
# The plugin loader scans the bus when TelephonyService starts. nac-mock-phone
# owns com.contiautomotive.PhonePlugin_BT; waiting here ensures the name is
# already on the bus before the scan. Never fails the unit: a timeout is
# reported and TelephonyService still starts (its own retry path stays intact).
set -u
BUS_NAME=${NAC_PHONE_PLUGIN_NAME:-com.contiautomotive.PhonePlugin_BT}
WAIT=${NAC_PHONE_PLUGIN_WAIT:-60}
DBUSSEND=${NAC_PHONE_PLUGIN_DBUSSEND:-/usr/bin/dbus-send}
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
        echo "NAC_MOCK_PHONE_PLUGIN_WAIT owner=1 name=$BUS_NAME wait=${n}s"
        exit 0
    fi
    n=$((n + 1))
    sleep 1
done
echo "NAC_MOCK_PHONE_PLUGIN_WAIT owner=0 name=$BUS_NAME wait=${WAIT}s"
exit 0
