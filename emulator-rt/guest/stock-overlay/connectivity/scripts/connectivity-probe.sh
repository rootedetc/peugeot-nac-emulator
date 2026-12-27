#!/bin/sh
# connectivity-probe.sh --- read-only D-Bus evidence for the connectivity
# mocks. Packed only by tools/native_connectivity_mocks.py; report.sh runs it
# when present. Every line is the system bus's own answer; no pixel, no mock
# reply is fabricated here.
set -u
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}
DBUSSEND=${NAC_CONNECTIVITY_DBUSSEND:-/usr/bin/dbus-send}
SYSTEMCTL=${NAC_CONNECTIVITY_SYSTEMCTL:-/usr/bin/systemctl}
DLT_DIR=${NAC_CONNECTIVITY_DLT_DIR:-/tmp/dltoffline}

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
    com.ovip.carplay.CarPlayQtService \
    com.contiautomotive.MirrorLink \
    com.contiautomotive.AAPService \
    com.contiautomotive.cedc; do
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

if owned com.contiautomotive.PhonePlugin_BT; then
    for spec in \
        "com.contiautomotive.PhonePlugin.Plugin.GetDeviceConnection" \
        "com.contiautomotive.PhonePlugin.Plugin.GetPhoneType" \
        "com.contiautomotive.PhonePlugin.Plugin.GetPhoneName" \
        "com.contiautomotive.PhonePlugin.Phone.GetBattery" \
        "com.contiautomotive.PhonePlugin.Phone.GetSignalStrength" \
        "com.contiautomotive.PhonePlugin.Phone.GetOperatorName"; do
        reply=$("$DBUSSEND" --system --print-reply --reply-timeout=8000 \
            --dest=com.contiautomotive.PhonePlugin_BT \
            /com/contiautomotive/PhonePlugin_BT/PPObject \
            "$spec" 2>&1)
        rc=$?
        echo "NAC_CONNECTIVITY_PHONE_CALL method=${spec##*.} rc=$rc"
        printf '%s\n' "$reply" | head -n 8 | sed 's/^/NAC_CONNECTIVITY_PHONE /'
    done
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

drive_name=com.ovip.hmi.DriveService
drive_pid=$("$SYSTEMCTL" show -p MainPID ovip-sys-veh-drive-app.service |
    sed -n 's/^MainPID=//p')
drive_owner=$("$DBUSSEND" --system --print-reply --reply-timeout=2000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.GetConnectionUnixProcessID "string:$drive_name" 2>/dev/null |
    awk '$1 == "uint32" {print $2; exit}')
drive_match=0
if [ -n "$drive_owner" ] && [ "$drive_owner" = "$drive_pid" ]; then
    drive_match=1
fi
echo "NAC_CONNECTIVITY_DRIVE name=$drive_name main=${drive_pid:-0} owner_pid=${drive_owner:-0} match=$drive_match"

inet_pid=$("$SYSTEMCTL" show -p MainPID ovip-sys-conn-internet-app.service 2>/dev/null |
    sed -n 's/^MainPID=//p')
inet_ids_pid=$("$DBUSSEND" --system --print-reply --reply-timeout=2000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.GetConnectionUnixProcessID \
    "string:com.ovip.hmi.internet.InternetDataService" 2>/dev/null |
    awk '$1 == "uint32" {print $2; exit}')
inet_wifiapp_pid=$("$DBUSSEND" --system --print-reply --reply-timeout=2000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.GetConnectionUnixProcessID \
    "string:com.wifiapp.service.dbus" 2>/dev/null |
    awk '$1 == "uint32" {print $2; exit}')
echo "NAC_CONNECTIVITY_INTERNET main=${inet_pid:-0} ids_pid=${inet_ids_pid:-0} wifiapp_pid=${inet_wifiapp_pid:-0}"
# W4 exports sgnIsDevicePluggedIn(bool) on the bus. requestCPGetButtonState
# is local to the Qt plugin. Observe the receiving slots even when both services
# own their names. Only retain known event names, never adjacent device data.
newest_dlt=$(ls -t "$DLT_DIR"/*.dlt 2>/dev/null | head -n 1)
dlt_text() {
    if command -v strings >/dev/null 2>&1; then
        strings "$newest_dlt" 2>/dev/null
    else
        LC_ALL=C tr -cs '\11\40-\176' '\n' <"$newest_dlt" 2>/dev/null
    fi
}
if [ -n "$newest_dlt" ]; then
    dlt_text |
        grep -aoE 'CCarPlayUSBManager::sltRoleSwitchDetected|CCarPlayConnectionManager::sltDevice(Added|Removed)|CarPlayDataService::sltDevicePluggedIn|InternetHMIBLAdaptor::sltCarPlayConnection(Enabled|Disabled)|InternetApiLowerLayerOvip::(requestCarplayScreen|requestAndroidAutoScreen|launchMirrorlinkScreen)' |
        tail -n 20 | sed 's/^/NAC_CONNECTIVITY_PROJECTION_DLT /'
fi
if [ "${inet_ids_pid:-0}" = 0 ]; then
    if [ -z "$newest_dlt" ]; then
        echo "NAC_CONNECTIVITY_INTERNET_DLT status=no_file"
    else
        dlt_lines=$(
            dlt_text |
                grep -aE 'InternetHMIMain|InternetDBusServer|InternetDataService|CWifiAppLogicMain|CWifiManagerService|readHardwareVariant|WIFI\.MgrService' |
                tail -n 25 | cut -c1-200
        )
        printf '%s\n' "${dlt_lines:-status=no_match}" | sed 's/^/NAC_CONNECTIVITY_INTERNET_DLT /'
    fi
fi

echo "NAC_CONNECTIVITY_END"
exit 0
