#!/bin/sh
# Passive snapshots only. No device opens, activation requests or notifications.
export PATH=/bin:/sbin:/usr/bin:/usr/sbin LC_ALL=C
unit=ovip-core-ssw-display-manager.service
for delay in 0 2 5 9 10; do
    sleep "$delay"
    read -r up rest < /proc/uptime
    echo "NAC_DISPMGR_SAMPLE uptime=$up"
    for dev in /dev/lvds_ts /dev/ttymxc4 /dev/vuc_pers /dev/fb0; do
        kind=absent
        [ -e "$dev" ] && kind=other
        [ -c "$dev" ] && kind=char
        echo "NAC_DISPMGR_DEVICE path=$dev type=$kind"
    done
    module=absent
    [ -d /sys/module/lvds_ts ] && module=present
    echo "NAC_DISPMGR_LVDS module=$module"
    ls -ln /dev/lvds_ts 2>/dev/null | sed 's/^/NAC_DISPMGR_LVDS /'
    for pid in $(pidof DispMgrDaemon 2>/dev/null); do
        for fd in /proc/"$pid"/fd/*; do
            path=$(readlink "$fd" 2>/dev/null)
            case "$path" in
                /dev/lvds_ts|/dev/ttymxc4|/dev/vuc_pers|/dev/fb0)
                    echo "NAC_DISPMGR_OPEN pid=$pid fd=${fd##*/} path=$path" ;;
            esac
        done
        for task in /proc/"$pid"/task/*; do
            wait_site=$(cat "$task/wchan" 2>/dev/null)
            # ARM EABI ioctl=54. Never emit pointer arguments.
            set -- $(cat "$task/syscall" 2>/dev/null)
            detail=
            if [ "$1" = 54 ]; then detail=" fd=$2 request=$3"; fi
            echo "NAC_DISPMGR_WAIT tid=${task##*/} wchan=${wait_site:-unknown} syscall=${1:-unknown}$detail"
        done
    done
    systemctl show -p MainPID -p ActiveState -p SubState -p Result -p Type \
        -p NotifyAccess -p WatchdogTimestampMonotonic "$unit" 2>/dev/null |
        sed 's/^/NAC_DISPMGR_UNIT /'
    # Config exports its lifecycle object on a unique connection.
    systemctl show -p MainPID -p ActiveState -p SubState -p Result \
        ovip-core-ssw-display-config.service 2>/dev/null |
        sed 's/^/NAC_DISPMGR_CONFIG /'
    names=$(dbus-send --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null)
    for name in DisplayConfigurationService DisplayManager sensor sensorserver; do
        case "$names" in
            *"\"com.contiautomotive.$name\""*) owner=1 ;;
            *'"org.freedesktop.DBus"'*) owner=0 ;;
            *) owner=unknown ;;
        esac
        echo "NAC_DISPMGR_BUS name=$name owner=$owner"
    done
done
journalctl -u "$unit" --no-pager -n 100 2>/dev/null |
    grep -aiE 'ioctl|invalid.fd|open.*fail|lvds|vuc_pers|ttymxc4|notify|ready=' |
    tail -n 10 | cut -c1-200 | sed 's/^/NAC_DISPMGR_LOG /'
echo NAC_DISPMGR_DONE
