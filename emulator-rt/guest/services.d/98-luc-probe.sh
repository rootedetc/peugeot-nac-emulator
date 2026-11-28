#!/bin/sh
# 98-luc-probe.sh - opt-in read-only capture of the real lifecycle stack (v4).
# Focus after the API/RE cycles: NSC/NSM/master state progression, the
# synthesized-target and LUC-seed effects, and the DLT logs (NSC/NSM log ONLY
# through DLT; their stderr files are empty with NAC_RT_DLT=0).
# Diagnostic only: every method call is a stock read-only query.
[ "${NAC_RT_LUC_PROBE:-0}" = "1" ] || return 0

nac_luc_send() {
    dest=$1; path=$2; call=$3; shift 3
    dbus-send --system --print-reply --reply-timeout=3000 \
        --dest="$dest" "$path" "$call" "$@" 2>&1
}

nac_luc_state() {
    echo "NAC_LUC_STATE_BEGIN n=$1 uptime=$(cut -d' ' -f1 /proc/uptime)"
    echo NAC_LUC_GETNODESTATE
    nac_luc_send org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetNodeState | tail -3
    echo NAC_LUC_GETAPPMODE
    nac_luc_send org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetApplicationMode | tail -3
    echo NAC_LUC_GETSESSIONSTATE
    nac_luc_send org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.GetSessionState \
        string:HmiSessionState int32:1 | tail -4
    echo NAC_LUC_CHECKLUCREQUIRED_NSM
    nac_luc_send org.genivi.NodeStateManager \
        /org/genivi/NodeStateManager/LifecycleControl \
        org.genivi.NodeStateManager.LifecycleControl.CheckLucRequired | tail -3
    echo NAC_LUC_STATE_END n=$1
}

nac_luc_lucfiles() {
    echo NAC_LUC_RUN_LUC
    ls -la /run/luc* /run/prohibit_service_start 2>&1 | head -10
    echo NAC_LUC_PERSIST
    ls -la /var/lib/node-startup-controller 2>&1 | head -10
    echo NAC_LUC_PERSIST_LAST_USER_CONTEXT
    od -An -tx1 /var/lib/node-startup-controller/last-user-conext 2>/dev/null | head -8
    echo NAC_LUC_HMI_LUC_FILE
    cat /Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/node/hmi-ovip-luc-application.txt 2>&1 | head -6
    echo NAC_LUC_CLIENT_LOGS
    for f in /tmp/nac-luc-client-*.log /tmp/nac-luc-manager-shim.log; do
        [ -f "$f" ] || continue
        echo "--- $f"
        head -n 30 "$f"
    done
}

nac_luc_logs() {
    echo NAC_LUC_SYSTEMDSHIM_LOG
    tail -n 300 /tmp/nac-hmi-systemdshim.log 2>/dev/null
    echo NAC_LUC_MASTER_LOG
    tail -n 250 /tmp/nac-hmi-master.log 2>/dev/null
    echo NAC_LUC_STAT_SPY
    grep -a 'NAC_STAT_SPY' /tmp/nac-hmi-master.log /tmp/nac-hmi-nsm.log \
        /tmp/nac-hmi-nsc.log 2>/dev/null | head -n 80
    echo NAC_LUC_DBUS_WATCH
    tail -n 200 /tmp/nac-dbus-watch.log 2>/dev/null
    echo NAC_LUC_NSC_STDERR
    tail -n 40 /tmp/nac-hmi-nsc.log 2>/dev/null
    tail -n 40 /tmp/nac-hmi-nsc-restart.log 2>/dev/null
    echo NAC_LUC_DLT_CTRL
    if [ -f /tmp/nac-dlt-receive.log ]; then
        grep -a 'CTRL' /tmp/nac-dlt-receive.log | tail -n 120
    fi
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        echo "NAC_LUC_DLT_OFFLINE_CTRL file=$f"
        /usr/bin/dlt-convert -a "$f" 2>/dev/null | grep -a 'CTRL' | tail -n 120
    done
    echo NAC_LUC_DLT_LUC
    if [ -f /tmp/nac-dlt-receive.log ]; then
        grep -aiE 'UIMP|WFAP|LUC|HMIMaster|showMainScreen' \
            /tmp/nac-dlt-receive.log | grep -av 'Error opening RTP' | tail -n 120
    fi
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        echo "NAC_LUC_DLT_OFFLINE_LUC file=$f"
        /usr/bin/dlt-convert -a "$f" 2>/dev/null |
            grep -aiE 'UIMP|WFAP|LUC|HMIMaster|showMainScreen' |
            grep -av 'Error opening RTP' | tail -n 120
    done
    echo NAC_LUC_DLT_NSM
    if [ -f /tmp/nac-dlt-receive.log ]; then
        grep -aiE 'NSM' /tmp/nac-dlt-receive.log | grep -av 'Error opening RTP' | tail -n 120
    fi
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        echo "NAC_LUC_DLT_OFFLINE_NSM file=$f"
        /usr/bin/dlt-convert -a "$f" 2>/dev/null | grep -aiE 'NSM' |
            grep -av 'Error opening RTP' | tail -n 120
    done
    echo NAC_LUC_DLT_END
}

(
    # NAC_RT_LUC_PROBE_SILENT=1 keeps the same read-only lifecycle calls but
    # sends the very large log dumps to /tmp/nac-luc-probe.log instead of the
    # 115200 UART, where they starve the HMI start on TCG. The calls are
    # unchanged; only their output destination is. Fetch the file afterwards
    # for the same evidence.
    if [ "${NAC_RT_LUC_PROBE_SILENT:-0}" = "1" ]; then
        exec >>/tmp/nac-luc-probe.log 2>&1
        echo "NAC_LUC_PROBE_SILENT_BEGIN uptime=$(cut -d' ' -f1 /proc/uptime)"
    fi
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
    echo NAC_LUC_NAMES
    nac_luc_send org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null |
        grep -o 'string "[^"]*"' | grep -aE 'ovip|genivi|systemd1|afw' | head -40
    nac_luc_lucfiles
    nac_luc_logs
    echo "NAC_LUC_PROBE_SAMPLE1_END uptime=$(cut -d' ' -f1 /proc/uptime)"
    sleep 120
    nac_luc_state 2
    echo NAC_LUC_SHIMMLOG2
    tail -n 120 /tmp/nac-hmi-systemdshim.log 2>/dev/null
    echo NAC_LUC_NSC_LOG2
    tail -n 30 /tmp/nac-hmi-nsc.log 2>/dev/null
    tail -n 30 /tmp/nac-hmi-nsc-restart.log 2>/dev/null
    echo NAC_LUC_DLT2
    if [ -f /tmp/nac-dlt-receive.log ]; then
        grep -aiE 'CTRL|LUC|HMIMaster|showMainScreen|NodeState' \
            /tmp/nac-dlt-receive.log | grep -av 'Error opening RTP' | tail -n 200
    fi
    echo NAC_LUC_MASTER_LOG2
    tail -n 120 /tmp/nac-hmi-master.log 2>/dev/null
    echo "NAC_LUC_PROBE_END uptime=$(cut -d' ' -f1 /proc/uptime)"
) &
