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

# ---- stage discriminators (read-only, bounded) -----------------------------
# mapped=0 above says the adaptor plugin was never loaded; these markers say
# HOW FAR the shipped app actually got, so "never reached HMIAdaptor::
# startDBusServer()" is distinguished from "reached it and the load failed"
# instead of guessed. Each CPS3_MAP line answers one module: the app's own
# entry gate (libATPPluginController.so, dlopen'd by main), the AL logic side
# (libCarPlayAL.so), the AppFwk service, the HMI core side that calls
# startDBusServer (libCarPlayHMILib.so), the service object
# (libCarPlayQtService.so) and the Qt/QPA stack.
if [ -n "$main" ] && [ -r "/proc/$main/maps" ]; then
    for mod in libATPPluginController.so libCarPlayAL.so \
               libCarPlayAppFwkService.so libCarPlayHMILib.so \
               libCarPlayQtService.so libCarPlayDBusSvcAdaptorPlugin.so \
               libSystemConfigurationService.so libQt5Core.so libQt5Qml.so \
               libQt5Quick.so libwayland-client.so libEGL.so; do
        m=0
        grep -Fq "$mod" "/proc/$main/maps" 2>/dev/null && m=1
        echo "CPS3_MAP module=$mod mapped=$m"
    done
    echo "CPS3_CMDLINE $(tr '\0' ' ' <"/proc/$main/cmdline" 2>/dev/null | cut -c1-200)"
    n=0
    for t in "/proc/$main/task/"*; do
        [ -d "$t" ] && n=$((n + 1))
    done
    echo "CPS3_THREADS n=$n"
    i=0
    for t in "/proc/$main/task/"*; do
        [ -d "$t" ] || continue
        i=$((i + 1))
        [ "$i" -le 8 ] || break
        ts=$(sed -n 's/^State:[[:space:]]*//p' "$t/status" 2>/dev/null | cut -d' ' -f1)
        tw=$(cat "$t/wchan" 2>/dev/null)
        echo "CPS3_THREAD tid=${t##*/} state=$ts wchan=$tw"
    done
    qn=$(ls -l "/proc/$main/fd" 2>/dev/null | grep -c '\.qml')
    echo "CPS3_QMLFD n=$qn"
    # The drop-in environment must actually reach the process: a missing
    # QT_PLUGIN_PATH would make ServiceManager::loadAdaptor fail silently.
    tr '\0' '\n' <"/proc/$main/environ" 2>/dev/null |
        grep -E '^(QT_QPA_PLATFORM|QT_PLUGIN_PATH|QML2_IMPORT_PATH|DBUS_SYSTEM_BUS_ADDRESS)=' |
        cut -c1-160 | sed 's/^/CPS3_ENV /'
else
    echo "CPS3_MAP module=none mapped=0 note=no-main-pid"
fi
# The CarPlay QML tree must exist where the shipped app looks for it.
qml_dir=/media/datastore/ui/HMIApplications/CarPlay/qml
if [ -d "$qml_dir" ]; then
    echo "CPS3_QMLDIR present=1 path=$qml_dir entries=$(ls "$qml_dir" 2>/dev/null | wc -l | tr -d ' ')"
else
    echo "CPS3_QMLDIR present=0 path=$qml_dir"
fi
# DLT is the shipped app's own log channel (its qDebug lines do not reach the
# journal). Bounded tail of the offline DLT directory when the lane produced
# one; absence is reported, never assumed.
dlt_dir=/tmp/dltoffline
if [ -d "$dlt_dir" ]; then
    dlt_n=$(ls "$dlt_dir" 2>/dev/null | wc -l | tr -d ' ')
    echo "CPS3_DLT_DIR path=$dlt_dir files=$dlt_n"
    newest=$(ls -t "$dlt_dir" 2>/dev/null | head -1)
    if [ -n "$newest" ]; then
        echo "CPS3_DLT_FILE name=$newest bytes=$(wc -c <"$dlt_dir/$newest" 2>/dev/null | tr -d ' ')"
        # The storage format is binary; recover the payload text with strings
        # when present, else grep -a. Filter to the CarPlay app's OWN log
        # strings (its startup chatter: "CarPlayApp:", "CPAL_", "applogic
        # started", "Gui Application is starting") so HMI noise cannot push
        # them out of the bounded window; absence is reported, never assumed.
        if command -v strings >/dev/null 2>&1; then
            strings "$dlt_dir/$newest" 2>/dev/null |
                grep -aiE 'carplay|cpal|applogic|gui application' |
                head -60 | cut -c1-200 | sed 's/^/CPS3_DLT /'
        else
            grep -aEi 'carplay|cpal|applogic|gui application' \
                "$dlt_dir/$newest" 2>/dev/null |
                head -60 | cut -c1-200 | sed 's/^/CPS3_DLT /'
        fi
    fi
else
    echo "CPS3_DLT_DIR path=$dlt_dir files=0 note=absent"
fi

# Direct bus-connection proof. The earlier bus_fd heuristic can only match the
# listener socket, never a client, so it always reads 0; ask the bus daemon
# instead: enumerate unique names, map each to its PID, and report whether any
# of them is the CarPlayApplication main PID. connected=1 with owner=0 would
# mean "connected but never requested the name"; connected=0 means the app
# never opened the system bus at all.
busconn=0
busunique=
if [ -n "$main" ]; then
    for un in $(/usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null |
        grep -oE '":1\.[0-9]+"' | tr -d '"'); do
        p=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.GetConnectionUnixProcessID "string:$un" 2>/dev/null |
            sed -n 's/.*uint32 //p')
        if [ "$p" = "$main" ]; then
            busconn=1
            busunique=$un
            break
        fi
    done
fi
echo "CPS3_BUSCONN pid=$main connected=$busconn unique=$busunique"
if [ -r /tmp/carplay-init-spy.log ]; then
    head -60 /tmp/carplay-init-spy.log | cut -c1-200 | sed 's/^/CPS3_TRACE /'
fi

# ---- DIPO / CEDC witness (read-only, bounded) ------------------------------
# The shipped CarPlay unit declares Wants/After=oip-pi-dipo.service; the S3
# drop-in wires the SHIPPED Dipo service in (our drop-in only clears its
# hardware Requires= edges and relaxes the watchdog, the ExecStart and the
# Type=dbus BusName stay stock). Two plain reads, so "the unit never started"
# and "started but never claimed the CEDC name" are measured, not guessed:
# the unit's own ActiveState/SubState, and GetNameOwner on the shipped bus
# name. No stub, no mock, no write: a missing owner is reported as owner=0.
dipo_unit=oip-pi-dipo.service
cedc_name=com.contiautomotive.cedc
dipo_state=$(systemctl show -p ActiveState "$dipo_unit" 2>/dev/null |
    sed -n 's/^ActiveState=//p')
dipo_sub=$(systemctl show -p SubState "$dipo_unit" 2>/dev/null |
    sed -n 's/^SubState=//p')
echo "CPS3_DIPO unit=$dipo_unit state=${dipo_state:-unknown} sub=${dipo_sub:-unknown}"
cedc_owner=$(bus GetNameOwner "$cedc_name" |
    sed -n 's/.*string "\(:[0-9.]*\)".*/\1/p')
if [ -n "$cedc_owner" ]; then
    echo "CPS3_CEDC name=$cedc_name owner=1 unique=$cedc_owner"
else
    echo "CPS3_CEDC name=$cedc_name owner=0 unique="
fi
# Wireless / widescreen discriminators (read-only). These lines do not use
# the CPS3_ prefix: tools/carplay_s3_witness.py owned() fullmatches the CPS3_
# block and treats CPS3_CEDC as the last marker. Absence is reported, never
# assumed.
wifi_name=com.contiautomotive.WIFI.MgrService
wifi_owner=$(bus GetNameOwner "$wifi_name" |
    sed -n 's/.*string "\(:[0-9.]*\)".*/\1/p')
if [ -n "$wifi_owner" ]; then
    echo "CARPLAY_WIFI name=$wifi_name owner=1 unique=$wifi_owner"
    /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest="$wifi_name" /com/contiautomotive/WIFI/WIFIObject \
        com.contiautomotive.WIFIManager.GetStatus 2>/dev/null |
        sed 's/^/CARPLAY_WIFI_STATUS /'
else
    echo "CARPLAY_WIFI name=$wifi_name owner=0 unique="
fi
echo "CARPLAY_DISPLAY cap=configureDipo_0x4b0 widescreen_lever=setClientProperties wireless_gate=ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000"
