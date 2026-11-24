#!/bin/sh
# Opt-in diagnostic only: broker registration has not been shown to publish
# QSFW objects. Do not alter the stock HMI client's session on ordinary boots.
if [ "${NAC_RT_HMI_REGISTER_PROBE:-0}" = 1 ]; then
    (
        tries=0
        while ! {
            dbus-send --system --print-reply --reply-timeout=1000 \
                --dest=org.ovip.uifwk /Public/Broker \
                org.freedesktop.DBus.Introspectable.Introspect >/dev/null 2>&1 &&
            dbus-send --system --print-reply --reply-timeout=1000 \
                --dest=org.freedesktop.DBus /org/freedesktop/DBus \
                org.freedesktop.DBus.NameHasOwner \
                string:com.ovip.uifwk.internalApplicationService 2>/dev/null |
                grep -q 'boolean true'
        }; do
            tries=$((tries + 1))
            if [ "$tries" -ge 120 ]; then
                echo NAC_HMI_REGISTER_READINESS_TIMEOUT
                exit 2
            fi
            sleep 2
        done
        sh /tmp/nac/nac-lifecycle-probe.sh
    ) >/tmp/nac-hmi-register.log 2>&1 &
fi
