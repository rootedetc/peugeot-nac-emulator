#!/bin/sh
# Native Wayland only. One vehicle HOME press after broker registration.
# The W63 integer-only call cannot carry the steering type or pressed byte.
# Separate read-only service during the QMP baselines. Do not pan or unblank
# the framebuffer. Missing driver attributes are unknown, never zero.
if [ "${1:-}" = observe ]; then
    fb=/sys/class/graphics/fb0
    sample() {
        value=unknown
        if [ -r "$1" ]; then read -r value < "$1" || value=unknown; fi
        printf '%s' "$value"
    }
    i=0
    while [ "$i" -lt 60 ]; do
        read -r uptime rest < /proc/uptime
        echo "NAC_STOCK_FB t=$uptime pan=$(sample "$fb/pan") blank=$(sample "$fb/blank") virtual=$(sample "$fb/virtual_size") consoleblank=$(sample /sys/module/kernel/parameters/consoleblank)"
        i=$((i+1))
        sleep 1
    done
    exit 0
fi

node=/dev/vuc_key
master_reader() {
    for proc in /proc/[0-9]*; do
        read -r name < "$proc/comm" 2>/dev/null || continue
        [ "$name" = UIFwkMasterProc ] || continue
        for fd in "$proc"/fd/*; do
            [ "$(readlink "$fd" 2>/dev/null)" = "$node" ] && return 0
        done
    done
    return 1
}

runup=/tmp/uifwk.internalapp.runup_complete
pending=/run/nac-home-retry.pending
write_frame() {
    # Linux O_RDWR prevents a blocking open if Master exits after the fd check.
    printf '\017\001\044\005\001' 1<>"$node"
}

# The stock ovip-sys-hmi-uifwk-runup-complete.path watches this exact file.
# Require a transition after a successful initial write. This is not proof
# of UserOn. Do not replay the broker handshake or any screen request.
if [ "${1:-}" = retry ]; then
    [ "${NAC_STOCK_HOME_RETRY:-0}" = 1 ] || exit 0
    if [ ! -f "$pending" ] || ! rm "$pending"; then
        echo NAC_HOME_RETRY_SKIP=not_armed
        exit 0
    fi
    read -r stamp rest < /proc/uptime || stamp=unknown
    echo "NAC_HOME_RETRY_WAIT=start uptime=$stamp attempts=0"
    i=0
    while [ ! -f "$runup" ] && [ "$i" -lt 60 ]; do
        sleep 1
        i=$((i+1))
    done
    read -r stamp rest < /proc/uptime || stamp=unknown
    if [ ! -f "$runup" ]; then
        echo "NAC_HOME_RETRY_WAIT=timeout uptime=$stamp attempts=$i"
        echo NAC_HOME_RETRY_SKIP=marker_timeout
    else
        echo "NAC_HOME_RETRY_WAIT=marker_found uptime=$stamp attempts=$i"
        if [ ! -p "$node" ] || ! master_reader; then
            echo NAC_HOME_RETRY_SKIP=no_master_fifo
        elif [ ! -f "$runup" ]; then
            echo NAC_HOME_RETRY_SKIP=marker_lost
        elif write_frame; then
            read -r stamp rest < /proc/uptime || stamp=unknown
            echo "NAC_HOME_RETRY_WRITE=0f01240501 marker=present uptime=$stamp"
            if [ -r /run/nac-home-window ] && read -r first last < /run/nac-home-window; then
                echo "$first $stamp" > /run/nac-home-window || echo NAC_HOME_WINDOW_SKIP=tmpfs
            fi
        else
            echo NAC_HOME_RETRY_WRITE=error
        fi
    fi
    exit 0
fi

# zonesChanged can try the file before runup, and QFile errors are
# unchecked. Observe it without delaying the single press or the report.
sample_runup() {
    marker=absent
    [ ! -f "$runup" ] || marker=present
    if [ -r /run/nac-full/home-watch.sh ]; then
        read -r stamp rest < /proc/uptime || stamp=unknown
        echo "NAC_HOME_WINDOW phase=$1 uptime=$stamp"
        case "$1" in
            before) home_start=$stamp ;;
            after) echo "${home_start:-unknown} $stamp" > /run/nac-home-window ||
                   echo NAC_HOME_WINDOW_SKIP=tmpfs ;;
        esac
    fi
    echo "NAC_STOCK_HOME_RUNUP_MARKER=$marker phase=$1"
}

home_handshake() {
    if [ ! -p "$node" ] || ! master_reader; then
        echo NAC_STOCK_HOME_SKIP=no_master_fifo
        return 1
    fi
    # Match the existing vehicle witness hotkey handshake. A successful
    # method return alone says nothing about the HMI's UserOn state.
    if [ "${NAC_STOCK_HOME_CALL:-0}" = 1 ]; then
        home_helper=/run/nac-full/libNacHomeCall.so
        if [ ! -s "$home_helper" ] || [ ! -r "$home_helper" ]; then
            echo NAC_STOCK_HOME_SKIP=missing_home_call
            return 1
        fi
        echo NAC_STOCK_HOME_CALL=private
        home_rc=0
        reply=$(NAC_DBUS_CALL_WAIT_MS=5000 \
            NAC_DBUS_CALL='org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltSetFirstTimeRunupIsDone|V:s:HMIInternalApplication' \
            LD_PRELOAD="$home_helper" /bin/busybox true) || home_rc=$?
        echo "NAC_STOCK_HOME_HK $reply"
        if [ "$home_rc" != 0 ] || [ "$reply" != 'REPLY ok type=2' ]; then
            echo "NAC_STOCK_HOME_SKIP=handshake rc=$home_rc"
            return 1
        fi
    else
        # Preserve the base helper's historical stdout-only handshake.
        reply=$(NAC_DBUS_CALL_WAIT_MS=5000 \
            NAC_DBUS_CALL='org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltSetFirstTimeRunupIsDone|V:s:HMIInternalApplication' \
            LD_PRELOAD=/tmp/nac/libNacDbusCall.so /bin/busybox true)
        echo "NAC_STOCK_HOME_HK $reply"
        case "$reply" in 'REPLY ok '*) ;; *) return 1 ;; esac
    fi
    return 0
}

home_write() {
    if write_frame; then
        if [ "${NAC_STOCK_HOME_RETRY:-0}" = 1 ] || [ -r /run/nac-full/home-watch.sh ]; then
            read -r stamp rest < /proc/uptime || stamp=unknown
            if [ "${NAC_STOCK_HOME_RETRY:-0}" = 1 ] && [ "$marker" = absent ] && [ ! -f "$runup" ]; then
                echo "$stamp" > "$pending" || echo NAC_HOME_RETRY_SKIP=arm_failed
            fi
            echo "NAC_HOME_INITIAL_WRITE uptime=$stamp"
        fi
        echo NAC_STOCK_HOME_WRITE=0f01240501
    else
        echo NAC_STOCK_HOME_WRITE=error
    fi
    # Detached screens only. Stock local screens have no shared ID, so
    # never hold up the boot report polling an empty detached registry.
    if [ -r /tmp/nac/services.d/libNacShmShow.so ]; then
        NAC_SHMSHOW_ACTION=show \
        NAC_SHMSHOW_NAME=HMI_2115 \
        NAC_SHMSHOW_EXACT=1 \
        NAC_SHMSHOW_WAIT_SECS=0 \
        LD_PRELOAD=/tmp/nac/services.d/libNacShmShow.so \
            /bin/busybox true 2>/tmp/nac/shm-show-hmi2115.log
        echo -n "NAC_STOCK_CAROUSEL_SHOW "
        cat /tmp/nac/shm-show-hmi2115.log 2>/dev/null || :
    else
        echo "NAC_STOCK_CAROUSEL_SHOW_SKIP reason=shm-show-helper-missing"
    fi
}

press_home() {
    home_handshake && home_write
    return 0
}

# A separate service starts after broker startup, so the marker producer is free.
if [ "${1:-}" = deferred ]; then
    [ "${NAC_STOCK_HOME_DEFERRED:-0}" = 1 ] || exit 0
    [ -f /run/nac-home-deferred.pending ] || exit 0
    rm /run/nac-home-deferred.pending || exit 0
    i=0
    while [ ! -f "$runup" ] && [ "$i" -lt 60 ]; do
        sleep 1
        i=$((i+1))
    done
    if [ ! -f "$runup" ]; then
        echo NAC_HOME_DEFERRED=marker_timeout
    elif [ ! -p "$node" ] || ! master_reader; then
        echo NAC_HOME_DEFERRED=no_master_fifo
    elif [ ! -f "$runup" ]; then
        echo NAC_HOME_DEFERRED=marker_lost
    else
        home_write
    fi
    exit 0
fi

# Observe NSM without taking ownership of stock sessions.
nsm_read() {
    method=$1
    shift
    if reply=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=1500 \
        --dest=org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer \
        "org.genivi.NodeStateManager.Consumer.$method" "$@" 2>&1); then
        reply=$(printf '%s' "$reply" | tr '\r\n' '  ')
    else
        reply=$(printf '%s' "$reply" | tr '\r\n' '  ')
        echo "NAC_STOCK_NSM_ERROR method=$method reply=$reply"
        reply=
        return 1
    fi
    echo "NAC_STOCK_NSM method=$method args=$* reply=$reply"
}
# W70 reached the broker but stayed at BaseRunning. Model only the
# missing NSC target transitions. HmiSessionState 3 is already active.
# Parse the typed payload, never the sender, serial or trailing status alone.
nsm_payload() {
    printf '%s\n' "$reply" | awk '{
        for (i=1; i<NF; i++) if ($i=="int32") {
            if (n++) printf " "
            printf "%s", $(i+1)
        }
    }'
}
nsm_set() {
    if reply=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=1500 \
        --dest=org.genivi.NodeStateManager /org/genivi/NodeStateManager/LifecycleControl \
        "org.genivi.NodeStateManager.LifecycleControl.$1" "int32:$2" 2>&1); then
        reply=$(printf '%s' "$reply" | tr '\r\n' '  ')
    else
        reply=$(printf '%s' "$reply" | tr '\r\n' '  ')
        echo "NAC_STOCK_NSM_ERROR method=$1 value=$2 reply=$reply"
        return 1
    fi
    echo "NAC_STOCK_NSM method=$1 value=$2 reply=$reply"
    [ "$(nsm_payload)" = 1 ]
}
nsm_application_mode() {
    set -- $(nsm_payload)
    [ "$#" = 2 ] || return 1
    case "$1" in
        0|1) ;;
        *) return 1 ;;
    esac
    case "$2" in
        0|1|2|3|4|5) printf '%s' "$2" ;;
        *) return 1 ;;
    esac
}
advance_node() {
    nsm_read GetApplicationMode || {
        echo NAC_STOCK_NSM_STOP=application_mode_unreadable
        return 1
    }
    app_mode=$(nsm_application_mode) || {
        echo NAC_STOCK_NSM_STOP=application_mode_unconfirmed
        return 1
    }
    nsm_read GetNodeState || {
        echo NAC_STOCK_NSM_STOP=node_state_unreadable
        return 1
    }
    [ "$(nsm_payload)" = "2 1" ] || return 0
    # GENIVI NsmApplicationMode_e::Normal is 4. Do not send an unnecessary
    # SetApplicationMode(4): NSM may reject an idempotent request as Parameter.
    if [ "$app_mode" != 4 ]; then
        nsm_set SetApplicationMode 4 || return 1
        nsm_read GetApplicationMode || {
            echo NAC_STOCK_NSM_STOP=application_mode_readback_failed
            return 1
        }
        app_mode=$(nsm_application_mode) || {
            echo NAC_STOCK_NSM_STOP=application_mode_readback_unconfirmed
            return 1
        }
        [ "$app_mode" = 4 ] || {
            echo NAC_STOCK_NSM_STOP=application_mode_changed
            return 1
        }
    fi
    for step in 3 4 5; do
        nsm_read GetNodeState
        case "$step:$(nsm_payload)" in
            "3:2 1"|"4:3 1"|"5:4 1") ;;
            *) echo NAC_STOCK_NSM_STOP=state_changed; return 0 ;;
        esac
        nsm_set SetNodeState "$step" || return 1
        sleep 1
    done
    nsm_read GetNodeState
    [ "$(nsm_payload)" = "5 1" ] || return 1
    echo NAC_STOCK_NSM_FULLY_OPERATIONAL=1
}
# Require both the broker drop-in and the disposable native launcher's boot flag.
# A /run latch prevents another attempt even after an ambiguous write timeout.
product_onuser() {
    read -r boot_flags < /proc/cmdline || return 1
    case " $boot_flags " in
        *" nac_product_onuser_snapshot=1 "*) ;;
        *) return 1 ;;
    esac
    [ -p "$node" ] && master_reader || return 1
    mkdir /run/nac-product-onuser.attempted 2>/dev/null || return 1

    service=org.genivi.NodeStateManager
    nsm_product_call "$service" GetSessionState || return 1
    sender=$(product_reply '1 1') || return 1
    # The stock platform-session setter arbitrates ownership. The getter only
    # exposes state/status. Use the same bus peer for the single write.
    nsm_product_call "$sender" SetSessionState string:org.nac.emulator.HomeDiagnostic int32:1 int32:32 ||
        return 1
    [ "$(product_reply '1')" = "$sender" ] || return 1
    nsm_product_call "$service" GetSessionState || return 1
    [ "$(product_reply '32 1')" = "$sender" ] || return 1
    echo "NAC_STOCK_PRODUCT_ONUSER=readback_confirmed state=32 seat=1 requested_owner=org.nac.emulator.HomeDiagnostic"
}

nsm_product_call() {
    destination=$1 product_method=$2
    shift 2
    if [ "$product_method" = GetSessionState ]; then set -- int32:1; fi
    product_rc=0
    product_raw=$(/usr/bin/timeout -t 3 -s KILL /usr/bin/dbus-send --system --print-reply --reply-timeout=1500 \
        --dest="$destination" /org/genivi/NodeStateManager/Consumer \
        "org.genivi.NodeStateManager.Consumer.$product_method" string:ProductLcSession "$@" 2>&1) ||
        product_rc=$?
    echo "NAC_STOCK_PRODUCT_RPC method=$product_method rc=$product_rc reply=$(printf '%s' "$product_raw" | tr '\r\n' '  ')"
    [ "$product_rc" = 0 ]
}

product_reply() {
    printf '%s\n' "$product_raw" | awk -v expected="$1" '
        NR == 1 && /^method return .*sender=:[0-9]+[.][0-9]+ / {
            for (i = 3; i <= NF; i++) {
                if ($i ~ /^sender=:[0-9]+[.][0-9]+$/) peer = substr($i, 8)
            }
            next
        }
        NR > 1 && NF == 2 && $1 == "int32" && $2 ~ /^[0-9]+$/ {
            # BusyBox 1.21 awk parses a name followed by "(" as a call.
            if (NR > 2) payload = payload " "
            payload = payload $2
            next
        }
        { malformed = 1 }
        END {
            if (malformed || !peer || payload != expected) exit 1
            print peer
        }
    '
}

if [ "${NAC_STOCK_PRODUCT_ONUSER:-0}" = 1 ]; then
    if [ "${NAC_STOCK_NSM_ADVANCE:-0}" != 0 ]; then
        echo NAC_STOCK_PRODUCT_ONUSER=conflicting_options
        exit 0
    fi
fi
if [ "${NAC_STOCK_NSM_ADVANCE:-0}" = 1 ]; then
    advance_node || echo NAC_STOCK_NSM_STOP=unconfirmed
else
    nsm_read GetApplicationMode || :
    nsm_read GetNodeState || :
    echo NAC_STOCK_NSM_ADVANCE=skipped
fi
nsm_read GetSessionState string:HmiSessionState int32:1
nsm_read GetSessionState string:ForegroundLUCRegisterSession int32:1
nsm_read GetSessionState string:ProductLcSession int32:1
if [ -e /dev/vuc_sys ]; then
    echo NAC_STOCK_VUC_SYS=present
else
    echo NAC_STOCK_VUC_SYS=absent
fi
if [ "${NAC_STOCK_HOME_RETRY:-0}" = 1 ]; then rm -f "$pending"; fi
sample_runup before
if [ -r /tmp/nac/libNacSignalSniff.so ]; then
    NAC_SNIFF_SECS=12 NAC_SNIFF_MATCH="path='/Public/Broker'" \
        LD_PRELOAD=/tmp/nac/libNacSignalSniff.so /bin/busybox true &
    observer=$!
    sleep 1
fi
if [ "${NAC_STOCK_PRODUCT_ONUSER:-0}" = 1 ] && ! product_onuser; then
    echo NAC_STOCK_PRODUCT_ONUSER=unconfirmed_home_skipped
else
    if [ "${NAC_STOCK_HOME_DEFERRED:-0}" = 1 ]; then
        if mkdir /run/nac-home-deferred.attempted 2>/dev/null; then
            if home_handshake; then
                : > /run/nac-home-deferred.pending || echo NAC_HOME_DEFERRED=arm_failed
            fi
        else
            echo NAC_HOME_DEFERRED=already_attempted
        fi
    else
        press_home
    fi
fi
if [ -n "$observer" ]; then wait "$observer" || :; fi
sample_runup after
