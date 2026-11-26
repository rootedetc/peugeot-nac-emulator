#!/bin/sh
# 98-luc-probe.sh - opt-in read-only capture of the real lifecycle stack (v3).
# The Apps/Nav chain is: NSC target_startup_monitor -> NSM node state ->
# LUC registration -> master show. NSC and NSM log ONLY through DLT, so with
# NAC_RT_DLT=0 their stderr files are empty and the handshake is invisible;
# this dump therefore records the DLT stream (live TCP + the daemon offline
# trace), the NSM state machine state, the full NSM/NSC D-Bus APIs and the
# LUC persistence files the stock luc-nsc.sh reads. Two samples so the
# target-driven node-state progression is visible.
# Diagnostic only: every method call is a stock read-only query.
[ "${NAC_RT_LUC_PROBE:-0}" = "1" ] || return 0

nac_luc_send() {
    # $1 = dest, $2 = path, $3 = interface.method, rest = dbus-send args
    dest=$1; path=$2; call=$3; shift 3
    dbus-send --system --print-reply --reply-timeout=3000 \
        --dest="$dest" "$path" "$call" "$@" 2>&1
}

nac_luc_introspect() {
    dest=$1; path=$2; limit=${3:-200}
    echo "NAC_LUC_INTROSPECT dest=$dest path=$path"
    dbus-send --system --print-reply --reply-timeout=3000 \
        --dest="$dest" "$path" \
        org.freedesktop.DBus.Introspectable.Introspect 2>&1 | head -n "$limit"
}

nac_luc_state() {
    echo "NAC_LUC_STATE_BEGIN n=$1 uptime=$(cut -d' ' -f1 /proc/uptime)"
    echo NAC_LUC_GETNODESTATE
    nac_luc_send org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetNodeState | tail -4
    echo NAC_LUC_GETAPPMODE
    nac_luc_send org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetApplicationMode | tail -4
    echo NAC_LUC_GETSESSIONSTATE
    nac_luc_send org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetSessionState \
        string:HmiSessionState int32:1 | tail -5
    echo NAC_LUC_GETIFACEVERSION
    nac_luc_send org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetInterfaceVersion | tail -4
    echo NAC_LUC_CHECKLUCREQUIRED_NSM
    nac_luc_send org.genivi.NodeStateManager \
        /org/genivi/NodeStateManager/LifecycleControl \
        org.genivi.NodeStateManager.LifecycleControl.CheckLucRequired | tail -4
    echo NAC_LUC_STATE_END n=$1
}

nac_luc_inventory() {
    echo NAC_LUC_NAMES
    nac_luc_send org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null |
        grep -o 'string "[^"]*"' | grep -aE 'ovip|genivi|systemd1|afw' | head -40
    echo NAC_LUC_PIDS
    pidof NodeStateManager node-startup-controller systemd UIFwkMasterProcess \
        HMIInternalApplication 2>/dev/null
    echo NAC_LUC_RUN_LUC
    ls -la /run/luc* /run/prohibit_service_start 2>&1 | head -10
    echo NAC_LUC_PERSIST
    ls -la /var/lib/node-startup-controller 2>&1 | head -10
    echo NAC_LUC_PERSIST_LAST_USER_CONTEXT
    cat /var/lib/node-startup-controller/last-user-conext 2>&1 | head -20
    echo NAC_LUC_PERSIST_LAST_USER_CONTEXT_LAST
    cat /var/lib/node-startup-controller/last-user-conext-last 2>&1 | head -20
    echo NAC_LUC_HMI_LUC_FILE
    cat /Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/node/hmi-ovip-luc-application.txt 2>&1 | head -10
    echo NAC_LUC_HMI_LUC_DEFAULT
    cat /Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/defaultData/hmi-ovip-luc-application.txt 2>&1 | head -10
    echo NAC_LUC_AUDIO_LUC_FILE
    cat /Data/mnt-wt/ovip-core-audio-system-adapter/user/1/FILE_OVIP_LUC_AUDIO_SRC 2>&1 | head -10
}

nac_luc_logs() {
    echo NAC_LUC_SYSTEMDSHIM_LOG
    tail -n 300 /tmp/nac-hmi-systemdshim.log 2>/dev/null
    echo NAC_LUC_NSC_STDERR
    tail -n 40 /tmp/nac-hmi-nsc.log 2>/dev/null
    echo NAC_LUC_NSM_STDERR
    tail -n 40 /tmp/nac-hmi-nsm.log 2>/dev/null
    echo NAC_LUC_CLIENT_LOGS
    for f in /tmp/nac-luc-client-*.log /tmp/nac-luc-manager-shim.log; do
        [ -f "$f" ] || continue
        echo "--- $f"
        head -n 40 "$f"
    done
    echo NAC_LUC_DLT_CTRL
    # NSC logs under DLT app id NSC, context CTRL.
    if [ -f /tmp/nac-dlt-receive.log ]; then
        grep -a 'CTRL' /tmp/nac-dlt-receive.log | tail -n 120
    fi
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        echo "NAC_LUC_DLT_OFFLINE_CTRL file=$f"
        /usr/bin/dlt-convert -a "$f" 2>/dev/null | grep -a 'CTRL' | tail -n 120
    done
    echo NAC_LUC_DLT_LUC
    # master (UIMP) + apps (WFAP) LUC handshake lines, no NSM RTP spam.
    if [ -f /tmp/nac-dlt-receive.log ]; then
        grep -aiE 'UIMP|WFAP|LUC|HMIMaster|showMainScreen|ShowMainScreen' \
            /tmp/nac-dlt-receive.log | grep -av 'Error opening RTP' | tail -n 150
    fi
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        echo "NAC_LUC_DLT_OFFLINE_LUC file=$f"
        /usr/bin/dlt-convert -a "$f" 2>/dev/null |
            grep -aiE 'UIMP|WFAP|LUC|HMIMaster|showMainScreen' |
            grep -av 'Error opening RTP' | tail -n 150
    done
    echo NAC_LUC_DLT_NSM
    # NSM state machine + LC client lines, minus the harmless old-RTP spam.
    if [ -f /tmp/nac-dlt-receive.log ]; then
        grep -aiE 'NSM' /tmp/nac-dlt-receive.log | grep -av 'Error opening RTP' | tail -n 150
    fi
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        echo "NAC_LUC_DLT_OFFLINE_NSM file=$f"
        /usr/bin/dlt-convert -a "$f" 2>/dev/null | grep -aiE 'NSM' |
            grep -av 'Error opening RTP' | tail -n 150
    done
    echo NAC_LUC_DLT_END
}

(
    # Wait (bounded) until both lifecycle services own their bus names.
    i=0
    while [ "$i" -lt 60 ]; do
        owned=$(dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner string:org.genivi.NodeStartupController1 \
            2>/dev/null | grep -c 'boolean true')
        [ "$owned" = "1" ] && break
        i=$((i+1)); sleep 2
    done
    echo "NAC_LUC_PROBE_BEGIN nsc_wait=${i}s uptime=$(cut -d' ' -f1 /proc/uptime)"
    sleep 25
    nac_luc_state 1
    nac_luc_inventory
    nac_luc_introspect org.genivi.NodeStateManager /org/genivi/NodeStateManager 60
    nac_luc_introspect org.genivi.NodeStateManager /org/genivi/NodeStateManager/LifecycleControl 260
    nac_luc_introspect org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer 260
    nac_luc_introspect org.genivi.NodeStartupController1 \
        /org/genivi/NodeStartupController1/NodeStartupController 240
    nac_luc_introspect org.genivi.NodeStartupController1 \
        /org/genivi/NodeStartupController1/ShutdownConsumer/0 100
    nac_luc_introspect org.genivi.NodeStartupController1 \
        /org/genivi/NodeStartupController1/LegacyAppHandler 100
    nac_luc_logs
    echo NAC_LUC_PROBE_SAMPLE1_END uptime=$(cut -d' ' -f1 /proc/uptime)
    sleep 120
    nac_luc_state 2
    echo NAC_LUC_SHIM_LOG2
    tail -n 250 /tmp/nac-hmi-systemdshim.log 2>/dev/null
    echo NAC_LUC_DLT2_LUC
    if [ -f /tmp/nac-dlt-receive.log ]; then
        grep -aiE 'CTRL|LUC|HMIMaster|showMainScreen|NodeState' \
            /tmp/nac-dlt-receive.log | grep -av 'Error opening RTP' | tail -n 250
    fi
    echo NAC_LUC_HMI_LOG_LUC
    grep -aiE 'luc|lifecycle|main.?screen|showmain' /tmp/nac-hmi-master.log 2>/dev/null |
        tail -n 60
    echo NAC_LUC_PROBE_END uptime=$(cut -d' ' -f1 /proc/uptime)
) &
