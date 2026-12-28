#!/bin/sh
# 01-sem-diag-probe.sh --- read-only SEM / Spy Engineering Mode snapshot.
#
# Reports presence and unit/bus state only. Never creates
# /tmp/.startSEMApplication (that path unit starts SEMApplication), never
# starts/restarts a unit, never writes /etc/sem.conf, and never prints
# cheat-code values -- only [cc:*] section headers.
#
# vehicle_tested=false, installable=false.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

echo "NAC_SEM_DIAG_BEGIN"

name_owner() {
    _name=$1
    if [ -x /usr/bin/dbus-send ]; then
        if /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner "string:$_name" 2>/dev/null |
            grep -q 'boolean true'; then
            echo 1
            return 0
        fi
        echo 0
        return 0
    fi
    echo unknown
}

unit_state() {
    _unit=$1
    if [ -x /usr/bin/systemctl ]; then
        # systemd 204 systemctl has no --value; parse Property=Value.
        _active=$(/usr/bin/systemctl show -p ActiveState "$_unit" 2>/dev/null |
            sed -n 's/^ActiveState=//p' | head -n 1 || true)
        _sub=$(/usr/bin/systemctl show -p SubState "$_unit" 2>/dev/null |
            sed -n 's/^SubState=//p' | head -n 1 || true)
        echo "active=${_active:-unknown} sub=${_sub:-unknown}"
        return 0
    fi
    echo "active=unknown sub=unknown"
}

echo "NAC_SEM_DIAG name=com.contiautomotive.ssw.sem owner=$(name_owner com.contiautomotive.ssw.sem)"
echo "NAC_SEM_DIAG name=com.contiautomotive.ssw.semfw owner=$(name_owner com.contiautomotive.ssw.semfw)"

if pidof SEMApplication >/dev/null 2>&1; then
    echo "NAC_SEM_DIAG process=SEMApplication running=1 pid=$(pidof SEMApplication 2>/dev/null | awk '{print $1}')"
else
    echo "NAC_SEM_DIAG process=SEMApplication running=0 pid=none"
fi
if pidof sem_dm_server >/dev/null 2>&1; then
    echo "NAC_SEM_DIAG process=sem_dm_server running=1 pid=$(pidof sem_dm_server 2>/dev/null | awk '{print $1}')"
else
    echo "NAC_SEM_DIAG process=sem_dm_server running=0 pid=none"
fi

echo "NAC_SEM_DIAG unit=ovip-sys-spy-semapplication.path $(unit_state ovip-sys-spy-semapplication.path)"
echo "NAC_SEM_DIAG unit=ovip-sys-spy-semapplication.service $(unit_state ovip-sys-spy-semapplication.service)"
echo "NAC_SEM_DIAG unit=ovip-core-ssw-semdaemon.service $(unit_state ovip-core-ssw-semdaemon.service)"

if [ -e /tmp/.startSEMApplication ]; then
    echo "NAC_SEM_DIAG trigger=/tmp/.startSEMApplication present=1"
else
    echo "NAC_SEM_DIAG trigger=/tmp/.startSEMApplication present=0"
fi

if [ -r /etc/sem.conf ]; then
    echo "NAC_SEM_DIAG conf=/etc/sem.conf readable=1"
    # Headers only. Values stay unread.
    grep '^\[cc:' /etc/sem.conf 2>/dev/null | while IFS= read -r _hdr; do
        echo "NAC_SEM_DIAG conf_header=${_hdr}"
    done
else
    echo "NAC_SEM_DIAG conf=/etc/sem.conf readable=0"
fi

echo "NAC_SEM_DIAG_END"
exit 0
