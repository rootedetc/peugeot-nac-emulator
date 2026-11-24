#!/bin/sh
# Round-7 app probe (guest, diagnostic): once a real app process owns its bus
# name, drive the STOCK show-main-screen paths at it and record state.
#  - bus inventory
#  - master-style broker signal sgnShowMainScreen(s,u) on the app's
#    /Public/Broker (what the master emits after ScreenManagerServer::requestShow)
#  - domain method sltOpenMediaScreen on the app's own adaptor
#  - app process state (wchan)
C=/tmp/nac/libNacDbusCall.so
call() { NAC_DBUS_CALL="$1" LD_PRELOAD=$C /bin/busybox true; }
echo AS_BEGIN
dbus-send --system --print-reply --reply-timeout=3000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.ListNames 2>&1 | tr ',' '\n' | grep -a string | head -60
echo AS_NAMES_DONE
B="com.ovip.interHMI.Communication.MediaHMI"
dbus-send --system --dest=$B --type=signal /Public/Broker \
    org.ovip.uifwk.clientbroker.sgnShowMainScreen string:"MediaApp" uint32:0 2>&1
echo AS_SGN_MAIN_SENT
dbus-send --system --print-reply --reply-timeout=5000 --dest=$B \
    /com/ovip/interHMI/Communication/MediaHMI \
    com.ovip.interHMI.Communication.MediaHMI.sltOpenMediaScreen 2>&1 | head -5
echo AS_OPEN_MEDIA_RC=$?
# also try the AFW control service path used by the master to (re)show apps
dbus-send --system --print-reply --reply-timeout=5000 \
    --dest=com.ovip.afw.ApplicationExecutionControl \
    /com/ovip/afw/ApplicationExecutionControl/ControlService \
    com.ovip.afw.ControlService.ControlServiceInterface.getRegisteredApplications 2>&1 | head -8
echo AS_AFW_RC=$?
pid=$(/bin/busybox pidof MediaApp 2>/dev/null | /usr/bin/awk '{print $1}')
echo AS_MEDIA_PID=$pid
if [ -n "$pid" ]; then
    echo -n "AS_WCHAN="; cat /proc/$pid/wchan 2>/dev/null; echo
    grep -a . /proc/$pid/status 2>/dev/null | head -3
fi
echo AS_DLT
grep -a -i -E "media|regist|afwk|error|fail|afw" /tmp/nac-dlt-receive.log 2>/dev/null | tail -50
echo AS_DLT_END
echo AS_END
