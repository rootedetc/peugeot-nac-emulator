#!/bin/sh
# connectivity-probe.sh --- read-only D-Bus evidence for the connectivity
# mocks. Packed only by tools/native_connectivity_mocks.py; report.sh runs it
# when present. Every line is the system bus's own answer; no pixel, no mock
# reply is fabricated here.
set -u
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}
DBUSSEND=${NAC_CONNECTIVITY_DBUSSEND:-/usr/bin/dbus-send}

owned() {
    "$DBUSSEND" --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null |
        grep -q 'boolean true'
}

echo "NAC_CONNECTIVITY_BEGIN"
for name in \
    com.contiautomotive.PhonePlugin_BT \
    com.contiautomotive.TelephonyService \
    com.ovip.hmi.PhoneService \
    com.contiautomotive.WIFI.MgrService \
    net.connman \
    com.wifiapp.service.dbus \
    com.ovip.hmi.internet.InternetDataService \
    com.ovip.carplay.CarPlayQtService; do
    if owned "$name"; then
        echo "NAC_CONNECTIVITY_NAME name=$name owner=1"
    else
        echo "NAC_CONNECTIVITY_NAME name=$name owner=0"
    fi
done

if owned com.contiautomotive.TelephonyService; then
    reply=$("$DBUSSEND" --system --print-reply --reply-timeout=8000 \
        --dest=com.contiautomotive.TelephonyService \
        /com/contiautomotive/TelephonyService/TSObject \
        com.contiautomotive.TelephonyService.PluginManager.GetPhoneDeviceList \
        2>&1)
    rc=$?
    echo "NAC_CONNECTIVITY_TELEPHONY_CALL method=GetPhoneDeviceList rc=$rc"
    printf '%s\n' "$reply" | head -n 40 | sed 's/^/NAC_CONNECTIVITY_TELEPHONY /'
fi

if owned com.contiautomotive.WIFI.MgrService; then
    reply=$("$DBUSSEND" --system --print-reply --reply-timeout=8000 \
        --dest=com.contiautomotive.WIFI.MgrService \
        /com/contiautomotive/WIFI/WIFIObject \
        com.contiautomotive.WIFIManager.GetStatus \
        2>&1)
    rc=$?
    echo "NAC_CONNECTIVITY_WIFI_CALL method=GetStatus rc=$rc"
    printf '%s\n' "$reply" | head -n 40 | sed 's/^/NAC_CONNECTIVITY_WIFI /'
fi

echo "NAC_CONNECTIVITY_END"
exit 0
