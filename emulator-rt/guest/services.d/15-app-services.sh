#!/bin/sh
# 15-app-services.sh - W1 master/ClientBroker bring-up for the HMI internal app.
#
# Sourced by rt-start.sh start_service_hooks() after the real org.ovip.uifwk
# master is up and before the HMI/on-demand apps start. It performs the stock
# internal-application broker registration exactly as the car HMI does
# (notes/RE-HMIAFKW.md §4/§6, notes/RE-REGDONE.md §3):
#
#   allocateBroker             V:s:HMIInternalApplication   (ClientId struct)
#   sltStartSession            V:s:HMIInternalApplication s:HmiSessionState
#                              s:HmiSessionState b:1
#   sltInitializationDone      V:s:HMIInternalApplication
#   setHMIInternalAppId        V:s:HMIInternalApplication      <- adaptor trigger
#   sltLUCEnable
#   sltAlive                   V:s:HMIInternalApplication s:HmiSessionState
#   sltMainScreenActive        V:s:HMIInternalApplication s:HmiSessionState
#   sltAddStatusLineGroup      V:s:HMIInternalApplication i:0|1 s:qrc:/...WHD.qml
#
# The ClientId is a struct with one QString, so the variant body is (s); a
# plain v:s leaves the id empty. The arguments are the shipped HMI ones; a
# wrong baseService leaves the broker descriptor unusable and the master never
# instantiates /com/ovip/afw/HmiAfwk/{InternalApp,Settings,...}Interface.
# libNacDbusCall.so is the variant-capable guest client (dbus-send 1.8 cannot
# express variants); each call is one process and sends NoReply.
#
# Markers: NAC_W1_BROKER_* / NAC_W1_HMIAFWK_* / NAC_W1_HMI_IFACE_*.
# Env: NAC_W1_BROKER_HOOK=1 enables (diagnostic only, default off); NAC_W1_BROKER_SECS bounds the retry loop.

[ "${NAC_W1_BROKER_HOOK:-0}" = "1" ] || { echo NAC_W1_BROKER_SKIPPED; return 0; }

NAC_W1_BUS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}
NAC_W1_CALL=/tmp/nac/libNacDbusCall.so
NAC_W1_PATH=/Public/Broker
NAC_W1_DEST=org.ovip.uifwk
NAC_W1_IF=org.ovip.uifwk.clientbroker
NAC_W1_APP=HMIInternalApplication
NAC_W1_SECS=${NAC_W1_BROKER_SECS:-150}

w1_owned() {
    dbus-send --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null \
        | grep -q 'boolean true'
}

w1_call() {   # method [spec...]
    m=$1; shift
    spec="$NAC_W1_DEST|$NAC_W1_PATH|$NAC_W1_IF.$m"
    for s in "$@"; do spec="$spec|$s"; done
    DBUS_SYSTEM_BUS_ADDRESS="$NAC_W1_BUS" NAC_DBUS_CALL="$spec" \
        LD_PRELOAD="$NAC_W1_CALL" /bin/busybox true >/dev/null 2>&1
    echo "NAC_W1_BROKER_CALL method=$m args=$*"
}

w1_hmi_afwk() {   # -> 0 if the HmiAfwk nodes are real D-Bus objects on the master
    has_com=0; has_int=0; has_set=0
    dbus-send --system --print-reply --reply-timeout=1500 --dest="$NAC_W1_DEST" / \
        org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null \
        | grep -q 'node name="com"' && has_com=1
    dbus-send --system --print-reply --reply-timeout=1500 --dest="$NAC_W1_DEST" \
        /com/ovip/afw/HmiAfwk/InternalAppInterface \
        org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null \
        | grep -q 'interface name="com.ovip.afw.HmiAfwk.InternalAppInterface"' && has_int=1
    dbus-send --system --print-reply --reply-timeout=1500 --dest="$NAC_W1_DEST" \
        /com/ovip/afw/HmiAfwk/SettingsInterface \
        org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null \
        | grep -q 'interface name="com.ovip.afw.HmiAfwk.SettingsInterface"' && has_set=1
    echo "NAC_W1_HMIAFWK_NODE com=$has_com internalapp=$has_int settings=$has_set"
    [ "$has_com" = 1 ] && [ "$has_int" = 1 ] && [ "$has_set" = 1 ]
}

w1_sequence() {
    w1_call allocateBroker "V:s:$NAC_W1_APP"
    w1_call sltStartSession "V:s:$NAC_W1_APP" "s:HmiSessionState" "s:HmiSessionState" "b:1"
    w1_call sltInitializationDone "V:s:$NAC_W1_APP"
    w1_call setHMIInternalAppId "V:s:$NAC_W1_APP"
    w1_call sltLUCEnable
    w1_call sltAlive "V:s:$NAC_W1_APP" "s:HmiSessionState"
    w1_call sltMainScreenActive "V:s:$NAC_W1_APP" "s:HmiSessionState"
    w1_call sltAddStatusLineGroup "V:s:$NAC_W1_APP" "i:0" \
        "s:qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml"
    w1_call sltAddStatusLineGroup "V:s:$NAC_W1_APP" "i:1" \
        "s:qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml"
}

if [ ! -e "$NAC_W1_CALL" ]; then
    echo NAC_W1_BROKER_MISSING path=$NAC_W1_CALL
    return 0
fi

# Foreground: the master must be initialized before the internal app is
# registered; start_service_hooks runs after rt-start's master wait.
i=0
while [ "$i" -lt 30 ]; do
    w1_owned "$NAC_W1_DEST" && break
    i=$((i+1)); sleep 1
done
if w1_owned "$NAC_W1_DEST"; then
    echo NAC_W1_BROKER_MASTER_READY wait=${i}s
    w1_sequence
    w1_hmi_afwk || echo NAC_W1_HMIAFWK_PENDING stage=after-sequence
else
    echo NAC_W1_BROKER_MASTER_ABSENT wait=${i}s
fi

# Diagnostic: keep only the foreground sequence (the background re-registration
# resets the broker descriptor type, which races the tile router's stock
# sltMainScreenActive LUC-context call).
if [ "${NAC_W1_ONCE:-0}" = "1" ]; then
    echo NAC_W1_ONCE_SKIP_BACKGROUND
    return 0
fi

# Background: the HMI starts after the hooks. Re-send the sequence once the HMI
# screen manager is up (its own broker registration precedes it), verify the
# adaptors and the HMI's own interface messages, and give the status-line
# groups their visibility inputs. Bounded; never blocks the boot.
(
    n=0
    while [ "$n" -lt "$NAC_W1_SECS" ]; do
        n=$((n+2))
        sleep 2
        w1_owned "$NAC_W1_DEST" || continue
        if ! w1_hmi_afwk >/dev/null 2>&1; then
            w1_call allocateBroker "V:s:$NAC_W1_APP"
            w1_call sltStartSession "V:s:$NAC_W1_APP" "s:HmiSessionState" "s:HmiSessionState" "b:1"
            w1_call sltInitializationDone "V:s:$NAC_W1_APP"
            w1_call setHMIInternalAppId "V:s:$NAC_W1_APP"
            w1_call sltLUCEnable
            w1_call sltAddStatusLineGroup "V:s:$NAC_W1_APP" "i:0" \
                "s:qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml"
            w1_call sltAddStatusLineGroup "V:s:$NAC_W1_APP" "i:1" \
                "s:qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml"
        fi
        if w1_owned org.ovip.uifwk.screenmanagerserver; then
            w1_call sltAlive "V:s:$NAC_W1_APP" "s:HmiSessionState"
            w1_call sltMainScreenActive "V:s:$NAC_W1_APP" "s:HmiSessionState"
            if w1_hmi_afwk; then
                echo "NAC_W1_HMIAFWK_READY attempts=$n"
                break
            fi
        fi
    done
    # HMI-side interface availability (the log is written by the HMI process).
    if [ -f /tmp/nac-combined-hmi.log ]; then
        na_int=$(grep -c 'IInternalApp interface is not av' /tmp/nac-combined-hmi.log 2>/dev/null)
        na_set=$(grep -c 'ISettings interface is not available' /tmp/nac-combined-hmi.log 2>/dev/null)
        echo "NAC_W1_HMI_IFACE internalapp_missing=$na_int settings_missing=$na_set"
    fi
) &
echo "NAC_W1_BROKER_HOOK_PID=$!"
return 0
