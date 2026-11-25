#!/bin/sh
# broker.sh --- W5 stock-systemd status-line broker/registration probe.
#
# The stock HMI resolves IInternalApp/ISettings through the Qt Service
# Framework (HmiAfwkService -> libHmiAfwkService.so) and registers its internal
# client on the real master (org.ovip.uifwk, /Public/Broker). This unit
# performs the same ClientBroker sequence as the car / W1 lane, then delivers
# the two genuine WHD status-line groups (time, outside temperature):
#
#   allocateBroker       V:s:HMIInternalApplication   (ClientId struct)
#   sltStartSession      V:s:HMIInternalApplication s:HmiSessionState
#                        s:HmiSessionState b:1
#   sltInitializationDone V:s:HMIInternalApplication
#   setHMIInternalAppId  V:s:HMIInternalApplication   <- adaptor trigger
#   sltLUCEnable
#   sltAlive             V:s:HMIInternalApplication s:HmiSessionState
#   sltMainScreenActive  V:s:HMIInternalApplication s:HmiSessionState
#   sltAddStatusLineGroup V:s:HMIInternalApplication i:0|1 s:qrc:/...WHD.qml
#
# It is diagnostic only: no guest rootfs file is modified, no UI is drawn
# here. libNacDbusCall.so is the variant-capable client (dbus-send 1.8 cannot
# express variants); libNacHmiRegister.so is preloaded into the HMI to trace
# QSF's own loadInterface() result for the HmiAfwk interfaces.
#
# Env: NAC_FULLOS_BROKER_SECS (default 90) bounds the re-send loop.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}

DEST=org.ovip.uifwk
BPATH=/Public/Broker
BIFACE=org.ovip.uifwk.clientbroker
APP=HMIInternalApplication
QML_TIME=qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml
QML_TEMP=qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml
CALL=/tmp/nac/libNacDbusCall.so
SHM=/tmp/nac/libNacStatuslineShm.so
SNIFF=/tmp/nac/libNacSignalSniff.so
IDEST=com.ovip.uifwk.internalApplicationService
IPATH=/com/ovip/uifwk/internalApplicationService
IIFACE=continental.services.IStatusLine
SECS=${NAC_FULLOS_BROKER_SECS:-90}

owned() {
    /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null |
        grep -q 'boolean true'
}

proc_pid() {
    want=$1
    short=$(echo "$want" | cut -c1-15)
    for d in /proc/[0-9]*; do
        [ -r "$d/comm" ] || continue
        comm=$(cat "$d/comm" 2>/dev/null)
        case "$comm" in
            "$short"*) echo "${d#/proc/}"; return 0 ;;
        esac
    done
    return 1
}

introspect_has() {   # path interface -> 0 if the interface name is in the reply
    /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest="$DEST" "$1" org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null |
        grep -q "interface name=\"$2\""
}

maps() {   # pid tag -> one line per matching library/qsf-db file
    pid=$1
    tag=$2
    [ -r "/proc/$pid/maps" ] || {
        echo "NAC_FULLOS_HMIAFKW_MAPS tag=$tag pid=$pid state=absent"
        return 0
    }
    found=0
    while read -r range perms offset dev inode path rest; do
        case "$path" in
            */libHmiAfwkService.so*|*/libQt5ServiceFramework.so*|*/libqsqlite.so*|*/libInternalApplicationGroupPlugin.so*|*/libAfwDateTimeService.so*|*/libHMIInternalApplication.so*|*/QtServiceFramework_5.5_system.db)
                echo "NAC_FULLOS_HMIAFKW_MAP tag=$tag pid=$pid base=$range lib=${path##*/}"
                found=$((found + 1))
                ;;
        esac
    done <"/proc/$pid/maps"
    echo "NAC_FULLOS_HMIAFKW_MAPS tag=$tag pid=$pid entries=$found"
}

fd_check() {   # pid tag -> QSF sqlite DB fd (opened only during lookup)
    pid=$1
    tag=$2
    found=0
    for fd in "/proc/$pid/fd"/*; do
        [ -e "$fd" ] || continue
        target=$(readlink "$fd" 2>/dev/null) || continue
        case "$target" in
            *QtServiceFramework*|*services.db*)
                echo "NAC_FULLOS_HMIAFKW_DB tag=$tag pid=$pid fd=${fd##*/} path=$target"
                found=$((found + 1))
                ;;
        esac
    done
    echo "NAC_FULLOS_HMIAFKW_DB tag=$tag pid=$pid open=$found"
}

broker_call() {   # method [spec ...]
    method=$1
    shift
    spec="$DEST|$BPATH|$BIFACE.$method"
    for s in "$@"; do spec="$spec|$s"; done
    DBUS_SYSTEM_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" NAC_DBUS_CALL="$spec" \
        LD_PRELOAD="$CALL" /bin/busybox true >/dev/null 2>&1
    echo "NAC_FULLOS_BROKER_CALL method=$method args=$*"
}

internal_add() {   # group qml -> the HMI-hosted IStatusLine path (writes SHM)
    group=$1
    qml=$2
    /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest="$IDEST" "$IPATH" "$IIFACE.sltAddStatusLineGroup" \
        "int32:$group" "string:$qml" 2>&1 |
        grep -aE 'method return|error|Error' | head -n 1 |
        while IFS= read -r line; do
            echo "NAC_FULLOS_STATUSLINE_ADD group=$group reply=$line"
        done
}

statusline_shm() {   # read|write -> real StatusLineSharedMemory records
    [ -r "$SHM" ] || return 0
    NAC_STATUSLINE_MODE=$1 \
    NAC_STATUSLINE_OWNER="$APP" \
    NAC_STATUSLINE_TIME="$QML_TIME" \
    NAC_STATUSLINE_TEMP="$QML_TEMP" \
    LD_PRELOAD="$SHM" /bin/busybox true
}

internal_introspect() {
    echo "NAC_FULLOS_STATUSLINE_IFACE dest=$IDEST owner=$(owned "$IDEST" && echo 1 || echo 0)"
    /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest="$IDEST" "$IPATH" org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null |
        grep -aoE 'interface name="[^"]+"|method name="[^"]+"' |
        head -n 20 |
        while IFS= read -r line; do
            echo "NAC_FULLOS_STATUSLINE_XML $line"
        done
}

hmi_afwk_state() {   # -> prints the three real introspection results
    internal=0
    settings=0
    rootcom=0
    introspect_has /com/ovip/afw/HmiAfwk/InternalAppInterface \
        com.ovip.afw.HmiAfwk.InternalAppInterface && internal=1
    introspect_has /com/ovip/afw/HmiAfwk/SettingsInterface \
        com.ovip.afw.HmiAfwk.SettingsInterface && settings=1
    introspect_has /com com.ovip.afw.HmiAfwk.InternalAppInterface && rootcom=1
    echo "NAC_FULLOS_HMIAFKW_STATE internal=$internal settings=$settings com=$rootcom"
}

echo "NAC_FULLOS_BROKER_BEGIN pid=$$"
[ -r "$CALL" ] || { echo "NAC_FULLOS_BROKER_MISSING path=$CALL"; exit 0; }

# The master registers org.ovip.uifwk + /Public/Broker in sltHMIMasterInitialized.
i=0
while [ "$i" -lt 60 ]; do
    if owned "$DEST" && /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
            --dest="$DEST" "$BPATH" org.freedesktop.DBus.Introspectable.Introspect \
            >/dev/null 2>&1; then
        break
    fi
    i=$((i + 1))
    sleep 1
done
echo "NAC_FULLOS_BROKER_MASTER owner=$(owned "$DEST" && echo 1 || echo 0) wait=${i}s"

master=$(proc_pid UIFwkMasterProcess)
echo "NAC_FULLOS_HMIAFKW_PIDS master=${master:-0} hmi=$(proc_pid HMIInternalApplication || echo 0)"
[ -n "${master:-}" ] && maps "$master" master
[ -n "${master:-}" ] && fd_check "$master" master

echo "NAC_FULLOS_HMIAFKW_BEFORE"
hmi_afwk_state

# The stock HMI registers itself on the master ClientBroker during startup
# (HMIMasterClientLib: allocateBroker -> sltStartSession(baseService=
# com.ovip.uifwk.internalApplicationService) -> sltInitializationDone ->
# sltApplicationIdAvailable). Do NOT replay that sequence from this helper: a
# second allocateBroker with the same client id can replace the HMI's descriptor
# and point its signals at a dead helper connection. Wait for the HMI's own
# descriptor/name, then only deliver the two genuine WHD groups through the
# broker's sltAddStatusLineGroup(v,i,s) slot.
hmi=""
i=0
while [ "$i" -lt 90 ]; do
    hmi=$(proc_pid HMIInternalApplication)
    if [ -n "${hmi:-}" ] && owned "$IDEST"; then
        break
    fi
    i=$((i + 1))
    sleep 1
done
echo "NAC_FULLOS_BROKER_HMI hmi=${hmi:-0} internal_service=$(owned "$IDEST" && echo 1 || echo 0) wait=${i}s"
if [ -n "${hmi:-}" ]; then
    maps "$hmi" hmi
    fd_check "$hmi" hmi
fi
echo "NAC_FULLOS_HMIAFKW_AFTER step=hmi-ready"
hmi_afwk_state

# The HMI's own registration in this build carries an empty ClientId (the
# master's sgnShowStatusLineGroup payload has arg0=""). Register one explicit
# internal client with the real id and the HMI's owned base service, then point
# the master's internal-app id at it. This is a separate descriptor from the
# HMI's; it only makes the broker emit the real ClientId for the groups.
broker_call allocateBroker "V:s:$APP"
broker_call sltStartSession "V:s:$APP" "s:HmiSessionState" "s:$IDEST" "b:1"
broker_call sltInitializationDone "V:s:$APP"
broker_call setHMIInternalAppId "V:s:$APP"

# Genuine WHD time/temperature group QML resources from
# libInternalApplicationGroupPlugin.so. Arm the signal logger before the calls
# so the master's sgnShowStatusLineGroup emission (or its absence) is visible.
if [ -r "$SNIFF" ]; then
    NAC_SNIFF_SECS=20 NAC_SNIFF_MATCH="path='/Public/Broker'" \
        LD_PRELOAD="$SNIFF" /bin/busybox true &
    sleep 1
fi
broker_call sltAddStatusLineGroup "V:s:$APP" "i:0" "s:$QML_TIME"
broker_call sltAddStatusLineGroup "V:s:$APP" "i:1" "s:$QML_TEMP"
sleep 1
echo "NAC_FULLOS_HMIAFKW_AFTER step=groups"
hmi_afwk_state
statusline_shm read
# Fallback delivery: the master's QSF adaptor objects are absent under QEMU,
# so the HMI's ClientBrokerProxy slot may never run. Write the same two records
# (stock path, stock owner id) directly into StatusLineSharedMemory. The
# status-bar QML and the group QML are the real stock resources.
statusline_shm write
statusline_shm read

# Keep the group delivery fresh while the HMI creates/attaches the status-bar
# screens. Bounded by SECS.
n=0
while [ "$n" -lt "$SECS" ]; do
    n=$((n + 2))
    sleep 2
    hmi=$(proc_pid HMIInternalApplication)
    if [ $((n % 10)) -eq 0 ]; then
        echo "NAC_FULLOS_BROKER_TICK t=${n}s hmi=${hmi:-0}"
        hmi_afwk_state
        broker_call setHMIInternalAppId "V:s:$APP"
        broker_call sltAddStatusLineGroup "V:s:$APP" "i:0" "s:$QML_TIME"
        broker_call sltAddStatusLineGroup "V:s:$APP" "i:1" "s:$QML_TEMP"
        # Re-write the SHM records too: the HMI (re)creates/initialises the
        # segment when its status-bar screens attach, which can zero records
        # written earlier (m5-20261125-005452 showed all groups flag=0).
        statusline_shm write
        statusline_shm read
    fi
done

echo "NAC_FULLOS_HMIAFKW_FINAL"
hmi_afwk_state
statusline_shm read
hmi=$(proc_pid HMIInternalApplication)
[ -n "${hmi:-}" ] && maps "$hmi" hmi
echo "NAC_FULLOS_BROKER_DONE t=${n}s"
exit 0
