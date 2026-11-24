#!/bin/sh
# Round-8 lifecycle probe (guest, diagnostic): drive the REAL NSM to
# FullyOperational/Normal, then register as the HMI internal app on the REAL
# master ClientBroker so the master publishes the HmiAfwk service objects on
# org.ovip.uifwk (paths /com/ovip/afw/HmiAfwk/*) and re-sends cached status-line
# groups. Sequence per notes/RE-HMIAFKW.md §6. Variant appId via
# libNacDbusCall.so. Nothing here draws UI.
C=/tmp/nac/libNacDbusCall.so
call() { NAC_DBUS_CALL="$1" LD_PRELOAD=$C /bin/busybox true; }
NSM_LC="org.genivi.NodeStateManager|/org/genivi/NodeStateManager/LifecycleControl|org.genivi.NodeStateManager.LifecycleControl."
NSM_C="org.genivi.NodeStateManager|/org/genivi/NodeStateManager/Consumer|org.genivi.NodeStateManager.Consumer."
B="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker."
A="v:s:HMIInternalApplication"
echo LC_BEGIN
call "${NSM_LC}SetApplicationMode|i:4"; echo LC_MODE4
call "${NSM_LC}SetNodeState|i:2"; echo LC_NS2
call "${NSM_LC}SetNodeState|i:3"; echo LC_NS3
call "${NSM_LC}SetNodeState|i:4"; echo LC_NS4
call "${NSM_LC}SetNodeState|i:5"; echo LC_NS5
call "${NSM_C}GetNodeState"; echo LC_GETNS
call "${NSM_C}GetApplicationMode"; echo LC_GETMODE
call "${NSM_C}SetSessionState|s:HmiSessionState|s:HmiSessionState|i:2|i:1"; echo LC_SS4
call "${NSM_C}SetSessionState|s:HmiSessionState|i:2"; echo LC_SS2
call "${NSM_C}GetSessionState|s:HmiSessionState|i:1"; echo LC_GETSS
echo LC_BROKER
call "${B}allocateBroker|$A"; echo LC_ALLOC
call "${B}sltStartSession|$A|s:HmiSessionState|s:com.ovip.uifwk.internalApplicationService|b:1"; echo LC_SESSION
call "${B}sltInitializationDone|$A"; echo LC_INITDONE
call "${B}setHMIInternalAppId|$A"; echo LC_SETID
call "${B}sltLUCEnable"; echo LC_LUC
call "${B}sltAlive|$A|s:HmiSessionState"; echo LC_ALIVE
call "${B}sltMainScreenActive|$A|s:HmiSessionState"; echo LC_MAIN
echo LC_GROUPS
call "${B}sltAddStatusLineGroup|$A|i:0|s:qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml"; echo LC_G0
call "${B}sltAddStatusLineGroup|$A|i:1|s:qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml"; echo LC_G1
call "${B}sltAddStatusLineGroup|$A|i:6|s:qrc:/InternalGroups/SETTINGS_0006_Group_ClimateLogic_WHD.qml"; echo LC_G6
call "${B}sltAddStatusLineGroup|$A|i:12|s:qrc:/InternalGroups/SETTINGS_0012_Group_WHDClimateLeftLogic_WHD.qml"; echo LC_G12
call "${B}sltAddStatusLineGroup|$A|i:13|s:qrc:/InternalGroups/SETTINGS_0013_Group_WHDClimateRightLogic_WHD.qml"; echo LC_G13
# numeric variant ids too (the internal app id may be numeric)
for id in 0 1 2; do
    call "${B}allocateBroker|v:u:$id"; echo "LC_ALLOC_U$id"
    call "${B}sltAddStatusLineGroup|v:u:$id|i:0|s:qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml"; echo "LC_GU${id}_0"
    call "${B}sltAddStatusLineGroup|v:u:$id|i:1|s:qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml"; echo "LC_GU${id}_1"
done
# direct HMI-owned internal service, full 2-arg form (i group, s qmlPath)
I="com.ovip.uifwk.internalApplicationService|/com/ovip/uifwk/internalApplicationService|com.ovip.uifwk.internalApplicationService."
call "${I}sltAddStatusLineGroup|i:0|s:qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml"; echo LC_IG0
call "${I}sltAddStatusLineGroup|i:1|s:qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml"; echo LC_IG1
call "${I}sltAddStatusLineGroup|i:6|s:qrc:/InternalGroups/SETTINGS_0006_Group_ClimateLogic_WHD.qml"; echo LC_IG6
call "${I}sltAddStatusLineGroup|i:12|s:qrc:/InternalGroups/SETTINGS_0012_Group_WHDClimateLeftLogic_WHD.qml"; echo LC_IG12
call "${I}sltAddStatusLineGroup|i:13|s:qrc:/InternalGroups/SETTINGS_0013_Group_WHDClimateRightLogic_WHD.qml"; echo LC_IG13
echo LC_VERIFY
echo "LC root introspect:"; dbus-send --system --print-reply --reply-timeout=4000 \
    --dest=org.ovip.uifwk / org.freedesktop.DBus.Introspectable.Introspect 2>&1 \
    | grep -a "node name" | head -10
echo "LC HmiAfwk node:"; dbus-send --system --print-reply --reply-timeout=4000 \
    --dest=org.ovip.uifwk /com org.freedesktop.DBus.Introspectable.Introspect 2>&1 \
    | grep -a "node name" | head -10
echo "LC InternalAppInterface introspect:"; dbus-send --system --print-reply --reply-timeout=4000 \
    --dest=org.ovip.uifwk /com/ovip/afw/HmiAfwk/InternalAppInterface \
    org.freedesktop.DBus.Introspectable.Introspect 2>&1 \
    | grep -aE "interface name|method name|signal name" | head -40
echo LC_END
