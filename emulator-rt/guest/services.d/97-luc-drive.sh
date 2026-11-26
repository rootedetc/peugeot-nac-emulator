#!/bin/sh
# 97-luc-drive.sh - opt-in gentle NSM lifecycle drive after the master is up.
# The stock NSC drives NSM to LUC registration, which makes NSM call the
# master's LifeCycleConsumer -> sgnBeginLUCRegistration -> startLUCApp. This
# script only calls the public NSM D-Bus API once, after the master and HMI
# have settled, so it does not race master initialisation.
[ "${NAC_RT_LUC_DRIVE:-0}" = "1" ] || return 0
(
    i=0
    while [ "$i" -lt 60 ]; do
        dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null |
            grep -q 'boolean true' && break
        i=$((i+1)); sleep 2
    done
    echo "NAC_LUC_DRIVE master_wait=${i} owned=$(dbus-send --system --print-reply \
        --reply-timeout=1000 --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null | grep -c 'boolean true')"
    sleep 20
    dbus-send --system --type=method_call --dest=org.genivi.NodeStateManager \
        /org/genivi/NodeStateManager/LifecycleControl \
        org.genivi.NodeStateManager.LifecycleControl.SetApplicationMode int32:4 2>/dev/null
    echo NAC_LUC_DRIVE appmode=4
    sleep 1
    dbus-send --system --type=method_call --dest=org.genivi.NodeStateManager \
        /org/genivi/NodeStateManager/LifecycleControl \
        org.genivi.NodeStateManager.LifecycleControl.SetNodeState int32:3 2>/dev/null
    echo NAC_LUC_DRIVE nodestate=3
    sleep 2
    dbus-send --system --type=method_call --dest=org.genivi.NodeStateManager \
        /org/genivi/NodeStateManager/Consumer \
        org.genivi.NodeStateManager.Consumer.SetSessionState \
        string:HmiSessionState int32:2 2>/dev/null
    echo NAC_LUC_DRIVE session=2
    sleep 2
    dbus-send --system --type=method_call --dest=org.genivi.NodeStateManager \
        /org/genivi/NodeStateManager/LifecycleControl \
        org.genivi.NodeStateManager.LifecycleControl.SetNodeState int32:5 2>/dev/null
    echo NAC_LUC_DRIVE nodestate=5
) &
