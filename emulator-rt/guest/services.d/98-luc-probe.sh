#!/bin/sh
# 98-luc-probe.sh - opt-in read-only capture of the real lifecycle stack logs.
# NSC/NSM/systemd-user logs live in /tmp/nac-hmi-*.log; this prints them plus
# the NSM D-Bus contract so the missing LUC step can be identified. The early
# dump + heartbeat lives in hmi-start.sh (luc_probe_early), which runs before
# the master may be wedged/out of reach for these late hooks.
[ "${NAC_RT_LUC_PROBE:-0}" = "1" ] || return 0
(
    sleep 30
    echo NAC_LUC_PROBE_BEGIN
    echo NAC_LUC_PROBE_NSC_LOG
    tail -100 /tmp/nac-hmi-nsc.log 2>/dev/null
    echo NAC_LUC_PROBE_NSM_LOG
    tail -100 /tmp/nac-hmi-nsm.log 2>/dev/null
    echo NAC_LUC_PROBE_SYSTEMDUSER_LOG
    tail -60 /tmp/nac-hmi-systemduser.log 2>/dev/null
    echo NAC_LUC_PROBE_SYSTEMDSHIM_LOG
    cat /tmp/nac-hmi-systemdshim.log 2>/dev/null | head -60
    echo NAC_LUC_PROBE_SHIM_FILE
    ls -l /tmp/nac/libNacSystemdShim.so 2>&1
    echo NAC_LUC_PROBE_SHIM_OWNER
    dbus-send --system --print-reply --dest=org.freedesktop.DBus \
        /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner \
        string:org.freedesktop.systemd1 2>&1 | tail -2
    echo NAC_LUC_PROBE_SHIM_DIRECT
    NAC_SYSTEMD_SHIM=1 LD_PRELOAD=/tmp/nac/libNacSystemdShim.so \
        /bin/busybox sleep 2 2>&1 | head -20
    echo NAC_LUC_PROBE_SHIM_DIRECT_DONE
    echo NAC_LUC_PROBE_MASTER_LOG
    tail -120 /tmp/nac-hmi-master.log 2>/dev/null
    echo NAC_LUC_PROBE_NAMES
    dbus-send --system --print-reply --dest=org.freedesktop.DBus \
        /org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>/dev/null |
        grep -o 'string "[^"]*"' | grep -aE 'ovip|genivi|systemd1' | head -40
    for path in /org/genivi/NodeStateManager/LifecycleControl \
                /org/genivi/NodeStateManager/Consumer; do
        echo "NAC_LUC_PROBE_INTROSPECT path=$path"
        dbus-send --system --print-reply --reply-timeout=2000 \
            --dest=org.genivi.NodeStateManager "$path" \
            org.freedesktop.DBus.Introspectable.Introspect 2>&1 | head -60
    done
    echo NAC_LUC_PROBE_NSM_STATE
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetNodeState 2>&1 | head -12
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetApplicationMode 2>&1 | head -8
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetSessionState \
        string:HmiSessionState int32:2 2>&1 | head -8
    echo NAC_LUC_PROBE_NSM_ROOT
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.genivi.NodeStateManager /org/genivi/NodeStateManager \
        org.freedesktop.DBus.Introspectable.Introspect 2>&1 | head -40
    echo NAC_LUC_PROBE_NSC_API
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null |
        grep -o 'string "org.genivi.NodeStartup[^"]*"' | \
        while read -r n; do
            n=${n#string \"}; n=${n%\"}
            echo "NAC_LUC_PROBE_NSC_NAME $n"
            for p in / /org /org/genivi /NodeStartupController1 \
                     /org/genivi/NodeStartupController \
                     /org/genivi/NodeStartupController/NodeStartupController \
                     /org/genivi/NodeStartupController/NodeStartupController1; do
                dbus-send --system --print-reply --reply-timeout=2000 \
                    --dest="$n" "$p" \
                    org.freedesktop.DBus.Introspectable.Introspect 2>&1 |
                    grep -aE 'interface name|method name|node name|error' | head -30
            done
    done
    echo NAC_LUC_PROBE_END
) &
