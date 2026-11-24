#!/bin/sh
# Round-6 trace probe (guest side, diagnostic only; draws nothing itself):
# 1. full object tree of org.ovip.uifwk and the AFW services on the private bus
# 2. ListNames
# 3. the stock group-add sweep (same as nac-group-probe.sh)
# 4. HMI process state
# Keep every command short: the serial console mangles long one-liners.
C=/tmp/nac/libNacDbusCall.so
B="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker."
call() { NAC_DBUS_CALL="$1" LD_PRELOAD=$C /bin/busybox true; }
intro() {
    dbus-send --system --print-reply --reply-timeout=4000 \
        --dest="$1" "$2" org.freedesktop.DBus.Introspectable.Introspect 2>&1 \
        | grep -E "node name|interface name" | head -60
}
echo TP_BEGIN
dbus-send --system --print-reply --reply-timeout=4000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.ListNames 2>&1 | tr ',' '\n' | grep -a string | head -80
echo TP_NAMES_DONE
echo TP_ROOT
echo "TP /"; intro org.ovip.uifwk /
echo "TP /Public"; intro org.ovip.uifwk /Public
echo "TP /Public/Broker"; intro org.ovip.uifwk /Public/Broker
echo "TP /shutdownclient"; intro org.ovip.uifwk /shutdownclient
echo TP_AFW_ROOT
echo "TP afw /"; intro com.ovip.afw.ApplicationExecutionControl /
echo TP_AFW_CLIENT
echo "TP afwclient /"; intro com.ovip.afw.ApplicationExecutionControlClient /
echo TP_INTRO_DONE
sh /tmp/nac/nac-group-probe.sh
echo TP_HMI_STATE
pid=$(/bin/busybox pidof HMIInternalApplication 2>/dev/null | /usr/bin/awk '{print $1}')
echo "TP_HMI_PID=$pid"
[ -n "$pid" ] && cat /proc/$pid/wchan 2>/dev/null; echo
[ -n "$pid" ] && grep -a -c . /proc/$pid/task/*/stack 2>/dev/null | head -3
echo TP_END
