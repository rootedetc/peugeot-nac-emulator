#!/bin/sh
# start-connectivity-apps.sh --- start the two shipped connectivity apps
# through systemd once the master, display and mock providers are up.
#
# The target-level Wants= can be ignored by systemd 204 when the target was
# already reached during sysinit; this oneshot uses the same `systemctl
# --no-block start` path the broker uses for every other carousel app, and
# prints one marker per request so the witness can tell which request ran.
set -u
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}
DBUSSEND=${NAC_CONNECTIVITY_DBUSSEND:-/usr/bin/dbus-send}
WAIT=${NAC_CONNECTIVITY_APPS_WAIT:-240}

owned() {
    "$DBUSSEND" --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null |
        grep -q 'boolean true'
}

echo "NAC_CONNECTIVITY_APPS_BEGIN prohibit=$([ -e /run/prohibit_service_start ] && echo 1 || echo 0)"
n=0
while [ "$n" -lt "$WAIT" ]; do
    if owned org.ovip.uifwk && owned com.ovip.hmi.PhonePlugin_BT; then
        break
    fi
    n=$((n + 1))
    sleep 1
done
echo "NAC_CONNECTIVITY_APPS_READY wait=${n}s master=$(owned org.ovip.uifwk && echo 1 || echo 0) uifwk=$(owned com.ovip.uifwk.internalApplicationService && echo 1 || echo 0)"
for unit in ovip-sys-conn-phone-app.service ovip-sys-conn-internet-app.service; do
    if /usr/bin/systemctl --no-block start "$unit"; then
        echo "NAC_CONNECTIVITY_APPS start=ok unit=$unit"
    else
        echo "NAC_CONNECTIVITY_APPS start=fail unit=$unit"
    fi
done
echo "NAC_CONNECTIVITY_APPS_END"
exit 0
