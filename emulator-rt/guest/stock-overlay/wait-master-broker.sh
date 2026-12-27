#!/bin/sh
# wait-master-broker.sh --- D-Bus readiness barrier for UIFwkMasterProcess.
#
# ovip-sys-hmi-uifwkmasterprocess.service is Type=simple, so systemd starts
# After= clients (such as ovip-sys-hmi-uifwkappprocess.service) immediately
# after fork, ~25 s before UIFwkMasterProcess registers org.ovip.uifwk and
# /Public/Broker under TCG. When HMIInternalApplication starts before
# /Public/Broker is ready, HMIMasterClientLib defers and later replays
# sltRegisterInputCommand before ClientBroker has transitioned the client's
# BrokerDescriptor state (+0x20) to 1 or 2, causing ClientBroker to drop both
# carousel HOME rows. Waiting for the real bus name and /Public/Broker object
# restores the stock startup ordering without modifying any shipped binary.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}

DEST=org.ovip.uifwk
BPATH=/Public/Broker
WAIT_SECS=${NAC_FULLOS_MASTER_WAIT_SECS:-120}

owned() {
    _master_names=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null)
    case "$_master_names" in
        *"\"$DEST\""*) return 0 ;;
        *'string "'*) return 1 ;;
    esac
    _master_reply=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$DEST" 2>/dev/null)
    case "$_master_reply" in
        *'boolean true'*) return 0 ;;
    esac
    return 1
}

broker_ready() {
    owned && /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest="$DEST" "$BPATH" org.freedesktop.DBus.Introspectable.Introspect \
        >/dev/null 2>&1
}

i=0
while [ "$i" -lt "$WAIT_SECS" ]; do
    if broker_ready; then
        echo "NAC_FULLOS_MASTER_WAIT ready=1 wait=${i}s"
        [ -d /run/nac-boot/milestones ] && : > /run/nac-boot/milestones/70-hmi-master 2>/dev/null
        exit 0
    fi
    i=$((i + 1))
    sleep 1
done
echo "NAC_FULLOS_MASTER_WAIT ready=0 wait=${i}s"
exit 0
