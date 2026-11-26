#!/bin/sh
# 96-luc-seed.sh - opt-in (NAC_RT_SEED_LUC=1) diagnostic that persists a Last
# User Context through the STOCK Node Startup Controller registration API and
# then restarts the NSC, so its luc-starter replays the LUC through the
# systemd1 shim (StartUnit luc@...). The helper makes the same three D-Bus
# calls the HMI master makes in production (BeginLUCRegistration ->
# RegisterWithLUC(a{ias}) -> FinishLUCRegistration); the file write is done by
# the real NSC code path, not by this script.
[ "${NAC_RT_SEED_LUC:-0}" = "1" ] || return 0
(
    i=0
    while [ "$i" -lt 60 ]; do
        dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner \
            string:org.genivi.NodeStartupController1 2>/dev/null |
            grep -q 'boolean true' && break
        i=$((i+1)); sleep 2
    done
    unit=${NAC_RT_SEED_LUC_UNIT:-luc@ovip-sys-conn-internet-app.service}
    echo "NAC_LUC_SEED_HOOK wait=${i}s unit=${unit}"
    NAC_LUC_SEED_UNIT="$unit" LD_PRELOAD=/tmp/nac/libNacLucSeed.so \
        /bin/busybox true 2>&1 | head -20
    sleep 1
    echo NAC_LUC_SEED_FILE
    ls -l /var/lib/node-startup-controller/last-user-conext 2>&1
    od -An -tx1 /var/lib/node-startup-controller/last-user-conext 2>/dev/null |
        head -8
    # Restart the stock NSC so luc_starter_start_groups() runs again and reads
    # the just-persisted context (the LUC is only read at NSC construction).
    nsc_pid=$(cat /tmp/nac-hmi-nsc.pid 2>/dev/null)
    echo "NAC_LUC_NSC_RESTART old_pid=${nsc_pid}"
    [ -n "$nsc_pid" ] && kill -TERM "$nsc_pid" 2>/dev/null
    sleep 2
    env LUC_PATH=/var/lib/node-startup-controller/last-user-conext \
        /usr/lib/node-startup-controller-1/node-startup-controller \
        > /tmp/nac-hmi-nsc-restart.log 2>&1 &
    echo "NAC_LUC_NSC_RESTARTED new_pid=$!"
) &
