#!/bin/sh
# A read-only probe. Address the unique owner so introspection cannot
# auto-start another provider or switch targets mid-sample.
unit=ovip-sys-conn-carplayapplication.service
name=com.ovip.carplay.CarPlayQtService
bus() {
    /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        "org.freedesktop.DBus.$1" "string:$2" 2>/dev/null
}
owner() {
    bus GetNameOwner "$name" | sed -n 's/.*string "\(:[0-9.]*\)".*/\1/p'
}
echo CPS3_BEGIN
if [ -z "$(owner)" ]; then
    mgt() {
        method=$1; shift
        /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
            --dest=com.ovip.afw.ApplicationExecutionControl \
            /com/ovip/afw/ApplicationExecutionControl/ManagementService \
            "com.ovip.afw.ManagementService.ManagementServiceInterface.$method" "$@" 2>/dev/null
    }
    ids=$(mgt onRequestApplicationList boolean:true | sed -n 's/.*uint64 \([0-9]*\).*/\1/p')
    echo "CPS3_AEC_IDS ids=$(echo $ids)"
    for app_id in $ids; do
        if mgt onRequestApplicationDetails "array:uint64:$app_id" "array:int32:0,1,2,3,4,5" |
            tr -s ' \n' ' ' | grep -Fq '43 61 72 50 6c 61 79'; then
            mgt onLaunchApplication "uint64:$app_id" "array:byte:" >/dev/null
            echo "CPS3_AEC_LAUNCH app_id=$app_id rc=$?"
            break
        fi
    done
fi
for attempt in 1 2 3 4 5 6 7 8 9 10 11 12; do
    unique=$(owner)
    [ -n "$unique" ] && break
    sleep 5
done
main=$(systemctl show -p MainPID "$unit" | sed -n 's/^MainPID=//p')
pid=0
iface=0
mapped=0
if [ -n "$unique" ]; then
    pid=$(bus GetConnectionUnixProcessID "$unique" | sed -n 's/.*uint32 //p')
    if /usr/bin/dbus-send --system --print-reply --reply-timeout=5000 \
        --dest="$unique" /com/ovip/carplay/CarPlayQtService \
        org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null |
        grep -Fq "interface name=\"$name.CarPlayQtServiceInterface\""; then
        iface=1
    fi
fi
grep -Fq '/libCarPlayDBusSvcAdaptorPlugin.so' "/proc/$main/maps" 2>/dev/null && mapped=1
echo "CPS3_PID main=$main owner=$pid mapped=$mapped iface=$iface"
echo "CPS3_BUS first=$unique last=$(owner)"
echo CPS3_DONE
# Raw unit journal tail (bounded to the last 400 lines): a count marker
# plus the first 10 lines when the unit logged anything at all. Separates
# "app logged a plugin failure" from "journal is empty".
jout=$(journalctl --no-pager -b -u "$unit" -n 400 -o cat 2>/dev/null)
jn=0
[ -n "$jout" ] && jn=$(printf '%s' "$jout" | grep -c '')
echo "CPS3_JOURNAL_LINES n=$jn"
[ "$jn" -gt 0 ] && printf '%s\n' "$jout" | head -10 | sed 's/^/CPS3_JOURNAL /'
# A connected UNIX client may have no local pathname. bus_fd=0 cannot
# exclude a connection. Check the local QSF provider separately.
cfg=0
grep -Fq '/libSystemConfigurationService.so' "/proc/$main/maps" 2>/dev/null && cfg=1
echo "CARPLAY_CFG main=$main mapped=$cfg"
state=$(sed -n 's/^State:[[:space:]]*//p' "/proc/$main/status" 2>/dev/null | cut -d ' ' -f1)
wchan=$(cat "/proc/$main/wchan" 2>/dev/null)
bus_fd=0
/usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
    --dest=com.ovip.afw.ApplicationExecutionControl \
    /com/ovip/afw/ApplicationExecutionControl/ManagementService \
    org.freedesktop.DBus.Introspectable.Introspect 2>&1 |
    grep -E 'method name=|arg ' | sed 's/^/CPS3_AEC_MGT /'
if [ -n "$main" ] && [ -d "/proc/$main/fd" ]; then
    for fd in "/proc/$main"/fd/*; do
        link=$(readlink "$fd" 2>/dev/null) || continue
        case $link in
            'socket:['*']')
                inode=${link#socket:[}
                inode=${inode%]}
                if grep -F " $inode " /proc/net/unix 2>/dev/null |
                    grep -Fq 'system_bus_socket'; then
                    bus_fd=1
                    break
                fi
                ;;
        esac
    done
fi
echo "CPS3_PROC state=$state wchan=$wchan bus_fd=$bus_fd"
/usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
    --dest=com.ovip.afw.ApplicationExecutionControl \
    /com/ovip/afw/ApplicationExecutionControl/ControlService \
    com.ovip.afw.ControlService.ControlServiceInterface.getRegisteredApplications 2>&1 |
    sed 's/^/CPS3_AEC_APPS /'
/usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
    --dest=com.ovip.afw.ApplicationExecutionControl \
    /com/ovip/afw/ApplicationExecutionControl/ControlService \
    org.freedesktop.DBus.Introspectable.Introspect 2>&1 |
    grep -E 'method name=|arg ' | sed 's/^/CPS3_AEC_IFACE /'
/usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
    --dest=com.ovip.afw.ApplicationExecutionControl \
    /com/ovip/afw/ApplicationExecutionControl/ManagementService \
    org.freedesktop.DBus.Introspectable.Introspect 2>&1 |
    grep -E 'method name=|arg ' | sed 's/^/CPS3_AEC_MGT /'
if [ -n "$main" ] && [ -d "/proc/$main/fd" ]; then
    for fd in "/proc/$main"/fd/*; do
        link=$(readlink "$fd" 2>/dev/null) || continue
        echo "CPS3_FD fd=${fd##*/} target=$link"
    done
fi
# Optional diagnostics only. DLT-only messages may never reach the journal.
journalctl --no-pager -b -u "$unit" -n 300 -o cat 2>/dev/null |
    grep -Ei 'CarPlay session|loadAdaptor|CarPlayDBusSvcAdaptorPlugin|registerService|DIPO_ON_OFF|appFwk_scGetFeature' |
    tail -20 | sed 's/^/CARPLAY_JOURNAL /'
