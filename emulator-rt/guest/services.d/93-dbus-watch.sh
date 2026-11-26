#!/bin/sh
# 93-dbus-watch.sh - opt-in (NAC_RT_DBUS_WATCH=1) passive D-Bus signal watcher.
# The master's ClientBroker sgnShowMainScreen and NSM's state/session signals
# are otherwise invisible in this lane (no dbus-monitor in the image). The
# watcher only adds match rules and logs; it never calls or replies.
[ "${NAC_RT_DBUS_WATCH:-0}" = "1" ] || return 0
(
    : > /tmp/nac-dbus-watch.log
    NAC_DBUS_WATCH_SECS="${NAC_RT_DBUS_WATCH_SECS:-600}" \
        LD_PRELOAD=/tmp/nac/libNacDbusWatch.so /bin/busybox true \
        > /tmp/nac-dbus-watch.log 2>&1
) &
