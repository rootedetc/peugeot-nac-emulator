#!/bin/sh
# 94-luc-session.sh - opt-in (NAC_RT_LUC_SESSION=1) drive of the stock NSM
# "LUC register" sessions.
#
# RE 2026-11-26 (shipped UIFwkMasterProcess + libNodeStateMachine):
#   - NSM SessionStateChanged("LUCRegisterSession", seat, 2) makes the master
#     emit sgnBeginLUCRegistration -> HMIMaster::sltRegisterLUCtoNSC ->
#     NSC RegisterWithLUC, and the master then sets
#     ForegroundLUCRegisterSession active;
#   - libNodeStateMachine LcCheckRegisterLUCStatus() calls NSC
#     FinishLUCRegistration once the audio + foreground LUC register sessions
#     are active.
# In production the audio lifecycle consumer (AudioSystemAdapter) and the HMI
# initiate this; the diagnostic lane runs neither (no audio adapter, and the
# HMI carousel never starts LUC registration), so this hook plays that missing
# conductor through the public NSM Consumer API. It does not fake any reply.
[ "${NAC_RT_LUC_SESSION:-0}" = "1" ] || return 0
(
    i=0
    while [ "$i" -lt 120 ]; do
        dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null |
            grep -q 'boolean true' && break
        i=$((i+1)); sleep 2
    done
    echo "NAC_LUC_SESSION master_wait=${i}s"
    # Let the HMI application start and register with the master's ClientBroker
    # first (the NSC RegisterWithLUC path needs the SSW broker client).
    sleep "${NAC_RT_LUC_SESSION_DELAY:-75}"
    # Open the stock NSC registration sequence, as the HMI/audio conductor does
    # around LUC registration; the master's RegisterWithLUC is only accepted
    # while this candidate is open.
    echo NAC_LUC_SESSION begin_registration
    dbus-send --system --print-reply --reply-timeout=3000 \
        --dest=org.genivi.NodeStartupController1 \
        /org/genivi/NodeStartupController1/NodeStartupController \
        org.genivi.NodeStartupController1.NodeStartupController.BeginLUCRegistration \
        2>&1 | tail -2
    sleep 1
    for pair in "LUCRegisterSession HmiLc" \
                "AudioLUCRegisterSession AudioSystemAdapter"; do
        set -- $pair
        name=$1; owner=$2
        echo "NAC_LUC_SESSION register name=$name owner=$owner"
        dbus-send --system --print-reply --reply-timeout=3000 \
            --dest=org.genivi.NodeStateManager \
            /org/genivi/NodeStateManager/Consumer \
            org.genivi.NodeStateManager.Consumer.RegisterSession \
            string:"$name" string:"$owner" int32:1 int32:1 2>&1 | tail -2
        sleep 1
        echo "NAC_LUC_SESSION activate name=$name"
        dbus-send --system --print-reply --reply-timeout=3000 \
            --dest=org.genivi.NodeStateManager \
            /org/genivi/NodeStateManager/Consumer \
            org.genivi.NodeStateManager.Consumer.SetSessionState \
            string:"$name" string:"$owner" int32:1 int32:2 2>&1 | tail -2
        sleep 2
    done
    for name in LUCRegisterSession AudioLUCRegisterSession \
                ForegroundLUCRegisterSession; do
        echo "NAC_LUC_SESSION state name=$name"
        dbus-send --system --print-reply --reply-timeout=3000 \
            --dest=org.genivi.NodeStateManager \
            /org/genivi/NodeStateManager/Consumer \
            org.genivi.NodeStateManager.Consumer.GetSessionState \
            string:"$name" int32:1 2>&1 | tail -3
    done
    # Give the master's async RegisterWithLUC a moment to land, then close the
    # sequence (the NSMC LcCheckRegisterLUCStatus may already have done it).
    sleep 3
    echo NAC_LUC_SESSION finish_registration
    dbus-send --system --print-reply --reply-timeout=3000 \
        --dest=org.genivi.NodeStartupController1 \
        /org/genivi/NodeStartupController1/NodeStartupController \
        org.genivi.NodeStartupController1.NodeStartupController.FinishLUCRegistration \
        2>&1 | tail -2
    echo NAC_LUC_SESSION_DONE
) &
