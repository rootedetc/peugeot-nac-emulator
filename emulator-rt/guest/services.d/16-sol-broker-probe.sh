#!/bin/sh
# One-shot experiment. Only included by the private carousel diagnostic initrd.
[ -f /tmp/nac/sol-broker-probe.enabled ] || return 0
(
    bus=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}
    export DBUS_SYSTEM_BUS_ADDRESS="$bus"
    dest=org.ovip.uifwk
    # This helper spells a variant containing (s) as V:<string>.
    # V:s:<string> would put the literal prefix "s:" in the ClientId.
    id=V:HMIInternalApplication
    introspect() {
        dbus-send --system --print-reply --reply-timeout=1500 --dest="$dest" "$1" \
            org.freedesktop.DBus.Introspectable.Introspect
    }
    broker() {
        method=$1
        shift
        spec="$dest|/Public/Broker|org.ovip.uifwk.clientbroker.$method"
        for arg in "$@"; do spec="$spec|$arg"; done
        echo "NAC_SOL_BROKER_CALL $method $*"
        NAC_DBUS_CALL="$spec" LD_PRELOAD=/tmp/nac/libNacDbusCall.so /bin/busybox true
    }
    nodes() {
        for node in / /com/ovip/afw/HmiAfwk/InternalAppInterface \
            /com/ovip/afw/HmiAfwk/SettingsInterface; do
            echo "NAC_SOL_INTROSPECT $1 $node"
            introspect "$node"
        done
    }
    nodes before
    broker allocateBroker "$id"
    broker sltStartSession "$id" s:HmiSessionState s:HmiSessionState b:1
    broker sltInitializationDone "$id"
    broker setHMIInternalAppId "$id"
    broker sltLUCEnable
    broker sltAlive "$id" s:HmiSessionState
    broker sltMainScreenActive "$id" s:HmiSessionState
    broker sltAddStatusLineGroup "$id" i:0 s:qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml
    broker sltAddStatusLineGroup "$id" i:1 s:qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml
    nodes after
    echo NAC_SOL_BROKER_PROBE_DONE
) >/tmp/nac-sol-broker.log 2>&1
cat /tmp/nac-sol-broker.log
return 0
