#!/bin/sh
# 43-nav-provider-canary.sh - prove what the provider helper does when the guest
# runs it, and record the exit status.
#
# Why this exists (rounds 1-3, notes/nav-provider-runs-2026-11-29.md):
# the loader prints every hook name, so "NAC_RT_SERVICE_HOOK 43-..." only proves
# the file was sourced, not that its body ran.  Round 3's console showed the
# loader line while /tmp/nac-canary.log never appeared, so the canary body
# itself is now written to log FIRST, before anything that could fail, and every
# later section appends to it.  The helper's own stdout+stderr are redirected by
# THIS script (never by the helper), and its exit status is printed.
#
# Default OFF.  NAC_RT_NAV_CANARY=1.  Writes only under /tmp.
[ "${NAC_RT_NAV_CANARY:-0}" = "1" ] || return 0

LOG=/tmp/nac-canary.log
HELP_OUT=/tmp/nac-canary-helper.log
SOCK=/tmp/nac-canary.sock

# Step 0: create the marker file before doing anything else.  If this file is
# missing after a boot, the body never ran; if it exists but stops early, the
# next line names the step that failed.
echo "NAC_CANARY_START pid=$$ date=$(date 2>/dev/null)" >"$LOG" 2>&1

{
    echo "NAC_CANARY_UID $(id -u 2>/dev/null)"
    echo "NAC_CANARY_CWD $(pwd 2>/dev/null)"
    echo "NAC_CANARY_SWITCH provider=${NAC_RT_PROFILE_PROVIDER:-unset} canary=${NAC_RT_NAV_CANARY:-unset} trace=${NAC_RT_PROFILE_PROVIDER_TRACE:-unset}"
    echo "NAC_CANARY_PATH $PATH"

    # 1. Can this shell write at all?
    if echo ok >/tmp/nac-canary-write-test 2>/dev/null; then
        echo "NAC_CANARY_WRITE ok"
    else
        echo "NAC_CANARY_WRITE failed"
    fi

    # 2. The helper, exactly as the provider hook resolves it.
    so=/tmp/nac/services.d/libNacProfileProvider.so
    [ -e "$so" ] || so=/tmp/nac/libNacProfileProvider.so
    echo "NAC_CANARY_HELPER path=$so exists=$([ -e "$so" ] && echo 1 || echo 0)"
    ls -l "$so" 2>&1 | while read -r l; do echo "NAC_CANARY_LS $l"; done
    echo "NAC_CANARY_HELPER_TYPE $(head -c 20 "$so" 2>/dev/null | od -An -c 2>/dev/null | head -1)"

    # 3. Run it with THIS script owning the redirects, capture rc explicitly.
    #    The guest busybox has no `timeout` applet, so bound it with sleep+kill.
    rm -f "$SOCK"
    : >"$HELP_OUT"
    NAC_PROFILE_PROVIDER_SOCK="$SOCK" \
    NAC_PROFILE_PROVIDER_TRACE=1 \
        "$so" </dev/null >>"$HELP_OUT" 2>&1 &
    helper_pid=$!
    echo "NAC_CANARY_HELPER_PID $helper_pid"
    sleep 3
    if kill -0 "$helper_pid" 2>/dev/null; then
        echo "NAC_CANARY_HELPER_STATE alive_after_3s"
        kill "$helper_pid" 2>/dev/null
        wait "$helper_pid" 2>/dev/null
        echo "NAC_CANARY_HELPER_RC killed"
    else
        wait "$helper_pid"
        echo "NAC_CANARY_HELPER_RC $?"
    fi
    echo "NAC_CANARY_HELPER_OUT_BYTES $(wc -c <"$HELP_OUT" 2>/dev/null)"
    echo "NAC_CANARY_HELPER_OUT_BEGIN"
    cat "$HELP_OUT" 2>&1
    echo "NAC_CANARY_HELPER_OUT_END"
    ls -l "$SOCK" 2>&1 | while read -r l; do echo "NAC_CANARY_SOCK $l"; done

    # 4. Does the exec'ed form (what the hook actually uses) behave differently?
    #    ${0##*/}-style: run it in its own subshell exactly as 42- does.
    : >"$HELP_OUT.exec"
    ( NAC_PROFILE_PROVIDER_SOCK="${SOCK}.exec" NAC_PROFILE_PROVIDER_TRACE=1 \
      exec "$so" ) </dev/null >>"$HELP_OUT.exec" 2>&1 &
    exec_pid=$!
    sleep 2
    if kill -0 "$exec_pid" 2>/dev/null; then
        echo "NAC_CANARY_EXEC_STATE alive_after_2s"
        kill "$exec_pid" 2>/dev/null
    else
        wait "$exec_pid"; echo "NAC_CANARY_EXEC_RC $?"
    fi
    echo "NAC_CANARY_EXEC_OUT_BYTES $(wc -c <"$HELP_OUT.exec" 2>/dev/null)"
    echo "NAC_CANARY_EXEC_OUT_BEGIN"
    cat "$HELP_OUT.exec" 2>&1
    echo "NAC_CANARY_EXEC_OUT_END"

    echo "NAC_CANARY_END"
} >>"$LOG" 2>&1
return 0
