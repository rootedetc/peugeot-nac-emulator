#!/bin/sh
# 02-dbus-hmi-snapshot.sh --- read-only D-Bus ownership snapshot.
#
# NameHasOwner only. Never claims or drops a bus name, never starts a unit,
# never writes a stock file.
#
# vehicle_tested=false, installable=false.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

echo "NAC_DBUS_HMI_SNAPSHOT_BEGIN"

name_owner() {
    _name=$1
    if ! command -v dbus-send >/dev/null 2>&1; then
        echo unknown
        return 0
    fi
    if dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$_name" 2>/dev/null |
        grep -q 'boolean true'; then
        echo 1
    else
        echo 0
    fi
}

snapshot() {
    _group=$1
    _name=$2
    echo "NAC_DBUS_HMI_SNAPSHOT group=${_group} name=${_name} owner=$(name_owner "$_name")"
}

# HMI
snapshot hmi org.ovip.uifwk
snapshot hmi org.ovip.uifwk.hmilc
snapshot hmi com.ovip.uifwk.internalApplicationService
# Media
snapshot media com.contiautomotive.Multimedia
snapshot media com.ovip.interHMI.Communication.MediaHMI
# Radio
snapshot radio com.ovip.interHMI.Communication.RadioHMI
snapshot radio com.continental_corporation.DBus.radioservices.RadioMessageService
# Climate
snapshot climate com.ovip.hmi.ClimateService
snapshot climate com.ovip.hmi.ClimateHMIService
# Drive
snapshot drive com.ovip.hmi.DriveService
# Phone
snapshot phone com.ovip.hmi.PhoneService
snapshot phone com.contiautomotive.TelephonyService
# Settings
snapshot settings com.ovip.interHMI.Communication.SettingsHMI
# CarPlay
snapshot carplay com.ovip.carplay.CarPlayQtService
# Internet
snapshot internet com.ovip.hmi.internet.InternetDataService
snapshot internet com.ovip.hmi.InternetService
# Wi-Fi
snapshot wifi com.contiautomotive.WIFI.MgrService
snapshot wifi com.wifiapp.service.dbus
# Nav
snapshot nav com.ovip.NavigationApplicationService.INavigation
snapshot nav com.tomtom.mapupdate.MapUpdate
# DisplayManager
snapshot display com.contiautomotive.DisplayManager
snapshot display com.contiautomotive.DisplayConfigurationService

echo "NAC_DBUS_HMI_SNAPSHOT_END"
exit 0
