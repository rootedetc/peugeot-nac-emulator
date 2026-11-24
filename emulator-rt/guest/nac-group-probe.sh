#!/bin/sh
# Diagnostic probe (guest side): add the STOCK WHD clock / outside-temperature
# status-line groups through the REAL UIFwk master ClientBroker API.
# The QML paths are the genuine resources embedded in the stock
# libInternalApplicationGroupPlugin.so; nothing here draws UI itself.
# dbus-send 1.8 cannot express the VARIANT applicationId, so the payload's
# libNacDbusCall.so (real libdbus via dlopen, preloaded into busybox) sends the
# calls described by NAC_DBUS_CALL = "dest|path|interface.method|spec|...".
C=/tmp/nac/libNacDbusCall.so
B="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker."
call() {
    NAC_DBUS_CALL="$1" LD_PRELOAD=$C /bin/busybox true
}

echo GP_BEGIN
echo GP_PUBLIC
dbus-send --system --print-reply --dest=org.ovip.uifwk /Public org.freedesktop.DBus.Introspectable.Introspect 2>&1 | grep -E "node name|method name|interface name" | head -40
# Direct stock path: the HMI's own InternalApplicationService exposes
# sltAddStatusLineGroup(qint32) (InternalAppPublicInterface -> CStatusLineManager).
# Group ids are the stock GroupArea enum (0=Time, 1=Temperature, 6=Climate,
# 10/11=WHD seat L/R, 12/13=WHD climate L/R).
I="com.ovip.uifwk.internalApplicationService|/com/ovip/uifwk/internalApplicationService|com.ovip.uifwk.internalApplicationService."
echo GP_INTERNAL_ADD
for g in 0 1 6 10 11 12 13; do
    echo "GP_IG $g"
    call "${I}sltAddStatusLineGroup|i:$g"
done
echo GP_INTERNAL_DONE
echo GP_SETID
call "${B}setHMIInternalAppId|v:t:1"
echo GP_LUC
call "${B}sltLUCEnable"
echo GP_ALIVE
call "${B}sltAlive|v:t:1|s:com.ovip.afw.ApplicationExecutionControl"
echo GP_MAIN
call "${B}sltMainScreenActive|v:t:1|s:com.ovip.afw.ApplicationExecutionControl"
echo GP_TIME_SWEEP
for i in 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do
    echo "GP_G $i"
    call "${B}sltAddStatusLineGroup|v:t:1|i:$i|s:qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml"
done
echo GP_TEMP
call "${B}sltAddStatusLineGroup|v:t:1|i:1|s:qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml"
echo GP_END
