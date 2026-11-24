#!/bin/sh
# Snapshot-only diagnostic. A broker ACK is not evidence of publication.
# Stock HmiAfwkService is a QSF plugin (Service.Location is a .so path,
# not a _q_ipc_addr: entry). Missing /com paths alone do not establish a
# failed client lookup. Also report the client's actual plugin/DB mappings.
set -u
helper=/tmp/nac/libNacHmiRegister.so
introspect() {
    dbus-send --system --print-reply --reply-timeout=4000 --dest=org.ovip.uifwk \
        "$1" org.freedesktop.DBus.Introspectable.Introspect
}
publication() {
    found=0
    for iface in InternalAppInterface SettingsInterface; do
        path=/com/ovip/afw/HmiAfwk/$iface
        if reply=$(introspect "$path" 2>&1); then
            echo "NAC_HMI_REGISTER introspection=$path $reply"
            case $reply in
                *"interface name=\"com.ovip.afw.HmiAfwk.$iface\""*) found=$((found + 1));;
            esac
        else
            echo "NAC_HMI_REGISTER introspection=$path $reply"
        fi
    done
    if [ "$found" -eq 2 ]; then
        echo NAC_HMI_REGISTER_ADAPTORS_READY
        return 0
    fi
    return 1
}
nsm() {
    role=$1 method=$2
    shift 2
    echo "NAC_HMI_REGISTER nsm=$role.$method $*"
    dbus-send --system --print-reply --reply-timeout=4000 \
        --dest=org.genivi.NodeStateManager "/org/genivi/NodeStateManager/$role" \
        "org.genivi.NodeStateManager.$role.$method" "$@" 2>&1
}
echo NAC_HMI_REGISTER_BEGIN
introspect / 2>&1
publication && exit 0
[ -r "$helper" ] || { echo NAC_HMI_REGISTER_HELPER_MISSING; exit 2; }
if [ "${NAC_HMI_REGISTER_DRIVE_NSM:-0}" = 1 ]; then
    nsm LifecycleControl SetApplicationMode int32:4
    nsm LifecycleControl SetNodeState int32:3
    nsm LifecycleControl SetNodeState int32:5
fi
nsm Consumer GetNodeState
nsm Consumer GetApplicationMode
nsm Consumer GetSessionState string:HmiSessionState int32:1
owner=$(
    dbus-send --system --print-reply --reply-timeout=4000 --dest=org.freedesktop.DBus \
        /org/freedesktop/DBus org.freedesktop.DBus.GetNameOwner \
        string:com.ovip.uifwk.internalApplicationService 2>/dev/null \
    | sed -n 's/^[[:space:]]*string "\(:[0-9.]*\)"$/\1/p'
)
for wire in struct string; do
    for base in HmiSessionState com.ovip.uifwk.internalApplicationService ${owner:+"$owner"}; do
        for order in before after; do
            echo "NAC_HMI_REGISTER case=$wire/$base/$order"
            NAC_HMI_REGISTER_BASE=$base NAC_HMI_REGISTER_ORDER=$order \
                NAC_HMI_REGISTER_WIRE=$wire LD_PRELOAD="$helper" /bin/busybox true
            publication && { introspect /; exit 0; }
        done
    done
done
introspect / 2>&1
for logfile in /tmp/nac-hmi-master.log /tmp/nac-combined-hmi.log; do
    [ -r "$logfile" ] || continue
    echo "NAC_HMI_REGISTER logfile=$logfile"
    grep -aE 'HmiAfwkService|sltHMIMasterInitialized|onUserChangeDetected|IInternalApp interface|ISettings interface|sltStartSession|setHMIInternalAppId' \
        "$logfile" | tail -60
done
for pid in $(/bin/busybox pidof HMIInternalApplication 2>/dev/null); do
    echo "NAC_HMI_REGISTER client_pid=$pid"
    grep -E 'libHmiAfwkService|libQt5ServiceFramework|libAfwDateTimeService|libqsqlite' \
        "/proc/$pid/maps" 2>/dev/null | awk '{print $NF}' | sort -u
    ls -l "/proc/$pid/fd" 2>/dev/null | grep -E 'services\.db|QtServiceFramework_'
done
echo NAC_HMI_REGISTER_ADAPTORS_MISSING
exit 1
