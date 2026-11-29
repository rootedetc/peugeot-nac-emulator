#!/bin/sh
# 43-nav-provider-canary.sh - does the guest actually execute a
# services.d/*.sh helper, and where does its output go?
#
# Why: two nav boots sourced 42-nav-profile-provider.sh (the loader printed
# "NAC_RT_SERVICE_HOOK 42-nav-profile-provider.sh") but produced not one line
# from the helper. That is ambiguous between
#   (a) the hook body never ran (a gate/early return), and
#   (b) it ran but its output never reached the console, and
#   (c) exec'ing the helper fails silently in the guest.
# Rather than guess a third time, this canary answers all three in ONE run with
# no QEMU-side risk: it touches a file, writes its own output to a file, and
# exec's the same helper under `sh -c` so a failure is reported as text.
#
# Default OFF.  NAC_RT_NAV_CANARY=1.  No shipped byte is touched; the canary
# writes only under /tmp.
[ "${NAC_RT_NAV_CANARY:-0}" = "1" ] || return 0

out=/tmp/nac-canary.log
{
    echo "NAC_CANARY_START hook=43-nav-provider-canary pid=$$"
    echo "NAC_CANARY_UID $(id -u 2>/dev/null)"
    echo "NAC_CANARY_CWD $(pwd 2>/dev/null)"
    echo "NAC_CANARY_SWITCH PROVIDER=${NAC_RT_PROFILE_PROVIDER:-unset} CANARY=${NAC_RT_NAV_CANARY:-unset}"
    # 1. can we write at all?
    if echo ok > /tmp/nac-canary-write-test 2>/dev/null; then
        echo "NAC_CANARY_WRITE ok"
    else
        echo "NAC_CANARY_WRITE failed"
    fi
    # 2. what does the provider helper do when invoked exactly as the hook does?
    so=/tmp/nac/services.d/libNacProfileProvider.so
    [ -e "$so" ] || so=/tmp/nac/libNacProfileProvider.so
    echo "NAC_CANARY_HELPER path=$so exists=$([ -e "$so" ] && echo 1 || echo 0)"
    ls -l "$so" 2>&1 | sed 's/^/NAC_CANARY_LS /'
    # 3. run it under the shell, backgrounded, and reap it after a bounded
    #    wait: the guest busybox has no `timeout` applet, so do not depend on
    #    one (a missing applet would look exactly like a helper failure).
    ( NAC_PROFILE_PROVIDER_SOCK=/tmp/nac-canary.sock \
      NAC_PROFILE_PROVIDER_TRACE=1 \
      "$so" ) >/tmp/nac-canary-helper.out 2>&1 &
    canary_pid=$!
    sleep 3
    kill "$canary_pid" 2>/dev/null
    echo "NAC_CANARY_HELPER_ALIVE $(kill -0 "$canary_pid" 2>/dev/null && echo 1 || echo 0)"
    sed 's/^/NAC_CANARY_HELPER_OUT /' /tmp/nac-canary-helper.out 2>/dev/null
    echo "NAC_CANARY_HELPER_OUT_BYTES $(wc -c </tmp/nac-canary-helper.out 2>/dev/null || echo none)"
    ls -l /tmp/nac-canary.sock 2>&1 | sed 's/^/NAC_CANARY_SOCK /'
    echo "NAC_CANARY_END"
} >>"$out" 2>&1
return 0
